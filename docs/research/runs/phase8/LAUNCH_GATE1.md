# Phase 8 gate, part 1: launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It launches and watches part 1 of the Phase 8 gate
(about 5.5 hours on a rented machine), then writes its report. Kevin approved the gate's cap,
$55 for both parts together, on 30 Nov 2026 (relayed by Manager Fred); this part's own cap is
$15 of it, already in the settings example.

The plan is `README.md` in this folder: section 4, "The gate", and section 6 (the costs and
the two parts); the job is `tools/phase8_gate/job.py` (its docstring has every step). Where
they differ from this brief, the brief wins (it never raises a cap). **Part 1 alone decides
nothing**: the gate passes, and the 1,024M file is promoted (the file Phase 8b and the app
use), only if part 1 and part 2 both pass. Part 2 (G4: B0 in the arena and on the held-out
tables) is a later PR with a brief of its own; this brief doesn't launch it, whatever part 1
shows.

---

You are launching and watching part 1 of the Phase 8 gate (cloud, about 5.5 hours, capped at
$15), then reporting its result. A rented 64-core machine takes four strategy files the
calibration trained (16M, 64M, 256M and 1,024M iterations, from its run in the bucket), plays
them against each other in the arena (the AIVAT check, G1, G2 and their repeats, minutes in
all), then trains a best response (BR6) against three of them at each of the six seats (G3,
about 5 hours), and writes a summary. The programs play only each other: nothing talks to any
poker site. The plan is `docs/research/runs/phase8/README.md`, section 4, "The gate"; read only
what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The gate's cap is $55 for both parts, approved by Kevin on 30 Nov 2026. This part's
  `BUDGET_USD` is 15; never raise it. Never `resume` or relaunch after the cap stops the run.
- Part 1 alone decides nothing, and nothing in it is run again: a result that misses is not
  measured again with more deals or other seeds (README, "Fixed once the run starts").
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (the Phase 7 Slumbot run's,
  `ps-hu-phase7-slumbot`, is live until about 2 Dec) or the `six-lean-1` run's folder in the
  bucket (its stage files and checkpoint stay as they are).
- Don't commit or push. Don't launch part 2. Rule 4 holds: no automated play on live sites,
  nothing on a platform that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds the Rust engine from this checkout's `engine/`, so the
tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/phase8_gate/job.py tools/calibration/job.py docs/research/runs/phase8/gate.json
ls docs/research/runs/phase8/results/calibration/{stages.jsonl,calibration-arena-sizing.json,calibration-br6.json}
```
A missing file: stop and ask Kevin (the gate's PR or the calibration's isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase8-gate1.env` and `--settings "$S"`. Write the
`--settings` flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words,
so that form fails. Shell variables don't carry over between your commands, so set `S` in each
one.
- If `~/.config/pokerscribe/cloud-phase8-gate1.env` is missing: copy
  `docs/research/runs/phase8/cloud-gate1.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env`
  (the calibration's: the same bucket, where the stage files are) with a small script that
  never prints the values and never edits that file. If it exists, don't overwrite it.
- The cap is approved (Kevin, 30 Nov 2026: $55 for both parts; part 1's `BUDGET_USD=15` is in
  the example). Tell Kevin before launching: "Part 1 of the Phase 8 gate: about 5.5 hours,
  about $8.30 at $1.51 an hour, capped at $15 of the $55 you approved. Part 2 (G4, B0) comes
  later with its own brief, capped at the other $40. Part 1 alone decides nothing."
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase8-gate1.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=15' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase8/cloud-gate1.env.example) && echo same
  C=~/.config/pokerscribe/cloud-phase8-calibration.env
  for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  Anything else (not 3, not one line, not "same", not three "same"): stop and ask Kevin.
- The bucket tables the stage files were trained with (Phase 6's, 138 MB): `ls -l
  ~/abstraction/k200`. If the folder is missing or empty, stop and ask Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and the
  calibration's must hold the four gate files at these sizes (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase8-gate1.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/six-lean-1-gate1/" 2>/dev/null | wc -l       # 0
  gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(16|64|256|1024)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The second must show exactly four files, `strategy-16000000.bps` 5881958691 bytes,
  `strategy-64000000.bps` 5881958692, `strategy-256000000.bps` 5881958695 and
  `strategy-1024000000.bps` 5881958696 (the sizes in the calibration's `stages.jsonl`; the job
  refuses other ones). Not 0, or not these four: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only these may be listed: the bucket, and
  the Phase 7 Slumbot run's machine `ps-hu-phase7-slumbot` (a c4a-highmem-8) and its disk of
  the same name, which may well be live. `(this run)` marks every machine these tools made, so
  that machine carries it too: that alone is not a stop. Write down each live machine and its
  type for the next check. Anything named `ps-six-lean-1-gate1` or `ps-six-lean-1`, or anything
  else (a machine or disk with another name, a static IP, a snapshot, an image): stop and ask
  Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed". It reads the
  project's CPU quota: this machine needs 64 vCPUs, and the limit is 72 with the Slumbot
  machine's 8 in use, so 64 fit. Its quota lines must include "CPUS_ALL_REGIONS has room for 64
  vCPUs" and one of:
  - "C4A CPU quota in us-central1 has room for 64 vCPUs": the usage was read, live machines
    included, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 64 vCPUs if no other C4A
    machine runs (usage not read)": N must be 64 plus the CPUs of every live C4A machine you
    wrote down: 72 with the Slumbot machine.
  - Less, a FIX line on a quota, or the quota not read: stop and tell Kevin part 1 waits until
    the Slumbot run ends (about 2 Dec) or for a quota increase.
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highcpu-64, SPOT, a
  100 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s, a build-mode bundle with
  `config/gate.json` and its trainer files (the job's Python files from `tools/phase8_gate` and
  `tools/calibration`, the k200 tables and the three calibration results), "price
  $1.5133/h" (with today's Spot price, a little different) and "cap $15.00 buys about 9.9 h",
  and `--max-run-duration` of about 35,700 s (9 h 55 min).

**3. Launch.**
```
mkdir -p ~/phase8
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase8-gate1.env recover 2>&1 | tee -a ~/phase8/gate1-recover.log
```

**4. Watch** every 30 to 60 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`),
`python -m tools.cloud --settings "$S" logs -n 5`, and `tail -5 ~/phase8/gate1-recover.log`.
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes or so: boot, the Rust build, copying the bucket tables, then
  `reusing strategy-...bps` for the four gate files (23.5 GB) in the logs;
- then `watch`'s progress counts the job's steps, 0 to 41: the 11 arena matches in the first
  few minutes (`aivat-identical`, `aivat-agreement`, `g1`, `g1-repeat`, six `g2-...`,
  `reversed`), then 30 BR6 seats, one about every 10.3 minutes (`g3-16M-t1-seat0` to
  `g3-256M-t1-seat5` in the logs), about 5.2 hours, then `"event":"done"`;
- after the AIVAT check, a step line `"step":"aivat"` with `"measure"` (`aivat` or `main`) and
  `"deals"` (46000 or 96000). Either is expected: write it down;
- memory: `watch`'s trainer figure is the job's own small process; the machine's figure on the
  same line is the one to read: under 40 GB used (BR6 measured 24.6 GB at its peak);
- artifacts growing (`gate-*.json`, `gate-summary.md`), no failed uploads;
- cost rising about $1.51 an hour, near $8.30 at the end;
- a restart after a preemption is normal (at most 10): the job downloads the four files again,
  checks their sha256 against the first start's, and runs again only the step it was in.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- no new step line for 30 minutes once the job has started;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if the files or the calibration's results aren't the pre-registered ones);
- the machine's memory passes 100 GB.

**5. On finish** (`gate1-recover.log` ends with "finished: the run is done", or the cap stopped
the run, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase8/gate1 --only 'gate-*'
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # the bucket (and the Slumbot run's if live)
```
Keep the bucket as it is: part 2 reads the same stage files from `six-lean-1`, and a later
pre-registration may use the 2,048M and 4,096M files there.

**6. Report.** Write `~/phase8/gate1-report.md` with:
- `~/phase8/gate1/gate-summary.md`, verbatim (if the cap stopped the run, its last version:
  what was measured, the rest "pending");
- from `gate-aivat.json`: `measure` and `deals`; from `gate-summary.json`: `part1`, and the
  state of G1, G2 and G3;
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/phase8/gate1`. Say
that part 1 alone decides nothing. Don't launch part 2.

---
