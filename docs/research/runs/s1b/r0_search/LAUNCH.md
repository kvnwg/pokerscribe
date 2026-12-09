# (b) on R0, the pilot: launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message, **once Manager Fred has sent the launch message** (the
run is pre-authorized under Kevin's small-run rule of 3 Dec 2026: cap $4.80, expected about 1.2
hours). It launches and watches one run on a rented 64-core machine, then writes its report.
Every command starts with `cd ~/pokerscribe && `, so each one works on its own in a new Terminal
window.

The plan is `PLAN.md` in this folder; the job is `tools/s1b_r0s/job.py` (its docstring has every
step). Where they differ from this brief, the brief wins (it never raises a cap).

---

You are launching and watching the pilot of search on R0 (cloud, capped at $4.80), then
reporting it. A rented 64-core machine with 512 GB takes Mark 3 (`strategy-1024000000.bps`, 5.9
GB) from the `six-lean-1` run in the bucket, builds its leaf tables (117.8 GB, kept on the
machine's disk) and its preflop leaf tables, then plays 1,200 hands at each of seven practice
tables: Mark 3's blueprint against B0, and the searcher S and its preflop variant against the
blueprint. It measures what the judged run will cost. The programs play only each other: nothing
talks to any poker site. Read only what a step below needs from
`docs/research/runs/s1b/r0_search/PLAN.md`.

| | |
| --- | --- |
| Settings | `~/.config/pokerscribe/cloud-s1b-r0s.env` |
| Example | `docs/research/runs/s1b/r0_search/cloud-s1b-r0s.env.example` |
| Run (machine `ps-<run>`) | `s1b-r0s-pilot` |
| Machine | c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 320 GB disk |
| Cap (`BUDGET_USD`) | $4.80 (Kevin's small-run rule: $5 or less, within 3 hours) |
| Central estimate | about 1.2 hours (0.8 to 1.8), about $2.80 at $2.34 an hour |
| Files reused from `six-lean-1` | `strategy-1024000000.bps` |
| The job's units | 157 (the leaf tables, the preflop leaf tables, 155 shards) |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after the cap stops
  the run.
- Nothing is run again: the pilot is read once, as it ends (PLAN.md, "The pilot").
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`six-lean-1` is only read).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds `search` from this checkout's `engine/`. The job refuses
(exit 2) unless the engine folder and the Python files the comparison imports are exactly the
ones `pilot.json` names, so check them here first.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_r0s/job.py docs/research/runs/s1b/r0_search/pilot.json
cd ~/pokerscribe && python3 -m tools.s1b_r0s.job --sources engine | python3 -c 'import json, sys; m = json.load(sys.stdin); c = json.load(open("docs/research/runs/s1b/r0_search/pilot.json"))["sources"]; print("engine", m["engine"]["digest"] == c["engine"]["digest"], "python", m["python"] == c["python"])'
```
The first must print nothing after the pull, the second both files, the third `engine True
python True`. Otherwise stop and ask Kevin (the job's PR isn't on main yet, main has changed the
engine or the comparison since, or the checkout has extra files under `engine/` or `app/`).

**2. Checks before launch.** Every `tools.cloud` command below writes the `--settings` flag
out in full: zsh doesn't split `P="--settings ..."; cmd $P` into two words.
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Mark 3 is) with a small script that never prints the
  values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/r0_search/cloud-s1b-r0s.env.example "$F" && python3 - "$F" "$C" <<'EOF'
  import sys
  f, c = sys.argv[1:]
  keys = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
  vals = {}
  for line in open(c):
      k, _, v = line.rstrip("\n").partition("=")
      if k in keys and v:
          vals[k] = v
  out = []
  for line in open(f):
      k, _, v = line.rstrip("\n").partition("=")
      out.append(f"{k}={vals[k]}\n" if k in vals and not v else line)
  open(f, "w").writelines(out)
  print("filled", len(vals))
  EOF
  ```
  It prints `filled 3` (nothing if the file was there already).
- Tell Kevin before launching: "The pilot of search on R0: about 1.2 hours (0.8 to 1.8), about
  $2.80 at $2.34 an hour, capped at $4.80."
- Ask Kevin for today's Spot price of c4a-highmem-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $2.2508, Kevin's figure of 5 Dec 2026; keep it if he has
  none). If today's price makes the cap buy less than 1.8 hours (the top of the estimate; the
  launch's dry run below prints it), stop and tell Kevin.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -x 'BUDGET_USD=4.80' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/r0_search/cloud-s1b-r0s.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  They must print `3` and the `BUDGET_USD` line, then `same`, then three `same` lines. Anything
  else: stop and ask Kevin.
- The bucket tables Mark 3 was trained with (Phase 6's, 138 MB). The job refuses other sizes:
  ```
  cd ~/pokerscribe && ls -l ~/abstraction/k200
  ```
  It must list `flop.abs` at 1449675 bytes, `turn.abs` at 14289343 and `river.abs` at
  123332276. Missing, empty or other sizes: stop and ask Kevin. Other files there are uploaded
  too (harmless, but write them down).
- This run's folder in the bucket must be empty (this is its first machine), and the
  `six-lean-1` run must hold Mark 3 at its size (names not printed):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-r0s.env) && gcloud storage ls "gs://$B/runs/s1b-r0s-pilot/" 2>/dev/null | wc -l
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-r0s.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/strategy-1024000000\.bps$/ {print $1}'
  ```
  The first must print `0`, the second `5881958696` (the job refuses another size, and checks
  the sha256 on the machine). Otherwise stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env leftovers`:
  write down every machine listed and its type. This run's own machine listed: stop and ask
  Kevin (it was launched already). Any machine of more than 8 vCPUs: stop and tell Kevin the
  run waits (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an
  image: stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env check`
  must end with "all checks passed". **The binding line is the global one:** the quota lines
  must include `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and
  "CPUS_ALL_REGIONS has room for 64 vCPUs". That line missing, a FIX line on it, or a limit
  other than 72: stop and tell Kevin the run waits. One C4A line must show room for 64 vCPUs
  as well: "C4A CPU quota in us-central1 has room for 64 vCPUs", or "... is N, room for 64
  vCPUs if no other C4A machine runs (usage not read)" with N at least 64 plus the CPUs of every
  live C4A machine you wrote down. Less, or a FIX line on it: stop and tell Kevin the run waits.
  The machine-type line must show c4a-highmem-64 with 512 GB.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env launch --dry-run`
  must show: "bundle ... (build mode, about 148 MB): config/pilot.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, about 210 trainer file(s) under files/" (the
  Python files of `app` and `tools`, and `files/k200/` with `river.abs`, `turn.abs`, `flop.abs`;
  the size and count a little different if main has moved); a machine `c4a-highmem-64`, `SPOT`,
  with `boot-disk-size=320GB`, `hyperdisk-balanced`, `provisioned-iops=4000` and
  `provisioned-throughput=1000` in its gcloud line; "price $2.3423/h (machine $2.2508, IP
  $0.0025, disk $0.0890)" (a little different with today's Spot price); "cap $4.80 buys about
  2.0 h"; and "GCE stops it after 2h2m57s of running" (about that). Otherwise stop and ask
  Kevin.

**3. Launch.**
```
cd ~/pokerscribe && mkdir -p ~/s1b-r0s && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env recover 2>&1 | tee -a ~/s1b-r0s/recover.log
```

**4. Watch** every 15 minutes, not more often (the run is short):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env logs -n 5
cd ~/pokerscribe && tail -5 ~/s1b-r0s/recover.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes: boot, the Rust build of `search`, the k200 tables, the pinned
  wheel (treys), then `reusing` Mark 3 (5.9 GB) in the logs;
- then the job's lines: `"event":"started"`, `"step":"sources"` done (Mark 3's sha256, a
  minute or two), `"step":"bindings"` done (a Rust build, a few minutes), `"step":"leaf"`
  running, then nothing new while the leaf tables are built (about 10 to 20 minutes, at most
  about 45; the build's own lines go to `s1b-r0s-leaf.err`), `"step":"leaf"` done,
  `"step":"pfleaf"` (a few minutes), `"step":"speed-record"`, `"step":"warm"` done (Mark 3,
  the leaf tables and the pfleaf read once into the page cache: its `bytes` about 125 GB, seconds
  to a few minutes), then `"step":"pool"` with 155 shards;
- then the progress rises by one a shard finished, to 157: the blueprint against B0 first (14
  shards, a few minutes each), then S (70 shards), then its preflop variant (70), minutes each,
  the stations and nits tables the slowest. About 45 of S's shards run at once, not 64: the job
  reserves each one's expected memory when it starts (PLAN.md, "The pilot", Memory);
- memory on `watch`'s line ("machine ... of 512 used") under about 340 GB (the job keeps 174 GB
  available, less what each running shard may still grow by, so the leaf tables stay in the
  page cache);
- artifacts growing (`s1b-r0s-*.json`, `.out`, `.err`), no failed uploads;
- cost rising about $2.34 an hour;
- a shard that fails once is run again ("attempt 1 exited with status ..." in the logs): write
  each down;
- a restart after a preemption is normal (at most 10): the job finds its results on the disk,
  checks Mark 3 again, goes on with the leaf build from its parts, and runs again only the
  shards that were running.

**5. Stop and ask Kevin** if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run (then step 6 and step 7);
- no new job line for 45 minutes before `"step":"pool"`, or no new progress line for 30 minutes
  after it;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if Mark 3 isn't the file expected, if the engine or the comparison's files aren't the
  launch commit's, if the k200 tables aren't their sizes, if the disk has under 250 GB free
  before the leaf build, or if the config isn't the planned one; it exits 1 if a build fails);
- a shard fails twice (a second "attempt 2 exited" line for the same shard): the job records
  it, goes on with the others (a restart too) and exits 2 at the end, naming it. Tell Kevin at
  once and let the run finish;
- more than three "attempt 1 exited" lines (something systematic);
- the machine's memory passes 470 GB.

**6. On finish** (`recover.log` ends with "finished: the run is done", or the cap stopped the
run, and `recover` has exited):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env artifacts --download ~/s1b-r0s/results --only 's1b-r0s-*'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-r0s/results/s1b-r0s-* > ~/s1b-r0s/sha256.txt && wc -l ~/s1b-r0s/sha256.txt
```
The second gives the final cost line; `cleanup` deletes the machine and its disk (the leaf
tables with it, as planned) and keeps the bucket. Keep the bucket as it is.

**7. If the cap stopped the run** (no `"event":"done"`, `s1b-r0s-summary.json` has
`"complete": false`): don't relaunch. The shards done are what the pilot measured; the manager
reads them as they are.

**8. Report.** Write `~/s1b-r0s/report.md` with:
- from `s1b-r0s-summary.json`: `complete`, `shards` (planned, done, failed), `peak_bytes`,
  `peak_private_bytes`, `least_available_bytes`, `machine`, `warm`, `pool`,
  `expected_private_bytes`, and for `builds.leaf` and `builds.pfleaf` their `seconds`,
  `cpu_seconds` and `bytes`;
- from `s1b-r0s-summary.json`, `by_comparison_table`, as a table: each row's `done`, `hands`,
  `cpu_seconds`, `max_private_bytes`, `major_faults` and `max_major_faults`. If a `t-` or `p-`
  row's `max_major_faults` is over 5,000, say so first, in bold (a stop in PLAN.md: the shards
  read the disk);
- from `s1b-r0s-sources.json`: Mark 3's sha256, which must equal
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` (the job refuses others,
  so a difference means something is wrong: say so first, in bold);
- `~/s1b-r0s/sha256.txt` (every downloaded file's sha256);
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, retried shards, warnings, what Kevin
  decided), and the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Don't read the comparisons' results or add them up: the pilot's figures are never read as a
result (PLAN.md), and the manager's session reads the shards. Check the file for any project,
bucket or account name, then tell Kevin it is ready to send to the manager session with the
folder zipped (`cd ~ && zip -q -r s1b-r0s-pilot.zip s1b-r0s`). Say that the pilot promotes and
changes nothing: it measures the judged run's cost and checks S on Mark 3 for a systematic
problem before that run is costed and capped.
