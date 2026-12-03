# Mark 3's menu error, one cloud job: launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message, **once Manager Fred has sent the launch message, and
only after BR6 on Mark 3 has finished and its machine is deleted** (the two need 64 of the
project's 72 vCPUs each). The run is pre-authorized under Kevin's small-run rule of 3 Dec 2026
once the manager approves it: cap $4.80, expected about 2.4 hours. It launches and watches one
run on a rented 64-core machine, then writes its report. Every command starts with
`cd ~/pokerscribe && `, so each one works on its own in a new Terminal window.

The plan is `README.md` in this folder; the job is `tools/s1b_menu/job.py` (its docstring has
every step). Where they differ from this brief, the brief wins (it never raises a cap).

---

You are launching and watching Mark 3's menu error (cloud, capped at $4.80), then reporting its
result. A rented 64-core machine takes Mark 3 (`strategy-1024000000.bps`, 5.9 GB) from the
`six-lean-1` run in the bucket, plays it against the simulator's bots and LBR6-wide-T, solves
about 260 of its turn and river decisions against a richer menu of bet sizes, and writes a
summary. The programs play only each other: nothing talks to any poker site. Read only what a
step below needs from `docs/research/runs/s1b/menu_mark3/README.md`.

| | |
| --- | --- |
| Settings | `~/.config/pokerscribe/cloud-s1b-menu.env` |
| Example | `docs/research/runs/s1b/menu_mark3/cloud-s1b-menu.env.example` |
| Run (machine `ps-<run>`) | `six-lean-1-s1b-menu` |
| Cap (`BUDGET_USD`) | $4.80 (Kevin's small-run rule: $5 or less, within 3 hours) |
| Central estimate | about 2.4 hours, about $3.6 at $1.51 an hour |
| Files reused from `six-lean-1` | `strategy-1024000000.bps` |
| The job's progress | 240 steps: 12 before the shards, 225 shards (a three-way river shard the sample doesn't reach counts as done at once), then the merge, the results and the bucket error |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after the cap stops
  the run: what is left is finished on the Mac (step 7).
- Nothing is run again: a result that misses is not measured again with more spots or other
  seeds (README.md, "Reading, fixed before the run").
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`six-lean-1` is only read).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac for the launch: `tools/cloud` and the job are
standard-library Python, and the rented machine builds `bank` and `lbr6` from this checkout's
`engine/`, so the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_menu/job.py docs/research/runs/s1b/menu_mark3/menu.json
cd ~/pokerscribe && python3 -m json.tool docs/research/runs/s1b/menu_mark3/menu.json | grep -c 0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445
```
The first must print nothing after the pull, the second both files, the third 1. Otherwise stop
and ask Kevin (the job's PR isn't on main yet).

**2. Checks before launch.** Every `tools.cloud` command below writes the `--settings` flag
out in full: zsh doesn't split `P="--settings ..."; cmd $P` into two words.
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Mark 3 is) with a small script that never prints the
  values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-menu.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/menu_mark3/cloud-s1b-menu.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
- Tell Kevin before launching: "Mark 3's menu error: about 2.4 hours, about $3.6 at $1.51 an
  hour, capped at $4.80. If Mark 3's spots solve much slower than the stand-in's, the cap stops
  it and the rest is finished on the Mac at $0."
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from Google's pricing pages on 27 Nov 2026;
  keep it if he has none). If today's price makes the central estimate (2.4 hours) cost more
  than $4.80, stop and tell Kevin.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-menu.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -x 'BUDGET_USD=4.80' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-menu.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/menu_mark3/cloud-s1b-menu.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-menu.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  They must print `3` and the `BUDGET_USD` line, then `same`, then three `same` lines. Anything
  else: stop and ask Kevin.
- The bucket tables Mark 3 was trained with (Phase 6's, 138 MB):
  `cd ~/pokerscribe && ls -l ~/abstraction/k200`. If the folder is missing or empty, stop and ask
  Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and the
  `six-lean-1` run must hold Mark 3 at its size (names not printed):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-menu.env) && gcloud storage ls "gs://$B/runs/six-lean-1-s1b-menu/" 2>/dev/null | wc -l
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-menu.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/strategy-1024000000\.bps$/ {print $1}'
  ```
  The first must print `0`, the second `5881958696` (the job refuses another size, and checks
  the sha256 on the machine). Otherwise stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env leftovers`:
  write down every machine listed and its type. This run's own machine listed: stop and ask
  Kevin (it was launched already). Any machine of more than 8 vCPUs (BR6 on Mark 3's
  `ps-six-lean-1-s1b-br6` among them): stop and tell Kevin the run waits (the global quota is
  72 and this machine needs 64). A static IP, a snapshot or an image: stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env check`
  must end with "all checks passed". **The binding line is the global one:** the quota lines
  must include `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and
  "CPUS_ALL_REGIONS has room for 64 vCPUs". That line missing, a FIX line on it, or a limit
  other than 72: stop and tell Kevin the run waits. One C4A line must show room for 64 vCPUs
  as well (the family's limit is 136): "C4A CPU quota in us-central1 has room for 64 vCPUs", or
  "... is N, room for 64 vCPUs if no other C4A machine runs (usage not read)" with N at least 64
  plus the CPUs of every live C4A machine you wrote down. Less, or a FIX line on it: stop and
  tell Kevin the run waits.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env launch --dry-run`
  must show: "bundle ... (build mode, about 9 MB): config/menu.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, about 210 trainer file(s) under files/" (the
  Python files of `app`, `tools` and `docs/research/runs/s0/menu_error`, and `files/k200/` with
  `river.abs`, `turn.abs`, `flop.abs`: about 147 MB with the real tables; the size and count a
  little different if main has moved); a machine `c4a-highcpu-64`, `SPOT`, with
  `boot-disk-size=100GB`, `hyperdisk-balanced`, `provisioned-iops=4000` and
  `provisioned-throughput=1000` in its gcloud line; "price $1.5133/h (machine $1.4459, IP
  $0.0025, disk $0.0649)" (a little different with today's Spot price); "cap $4.80 buys about
  3.2 h"; and "GCE stops it after 3h10m18s of running" (about that). Otherwise stop and ask
  Kevin.

**3. Launch.**
```
cd ~/pokerscribe && mkdir -p ~/s1b-menu && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env recover 2>&1 | tee -a ~/s1b-menu/recover.log
```

**4. Watch** every 30 minutes, not more often:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env logs -n 5
cd ~/pokerscribe && tail -5 ~/s1b-menu/recover.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes: boot, the Rust build of `bank`, the k200 tables, the pinned wheel
  (treys), then `reusing` Mark 3 (5.9 GB) in the logs;
- then the job's lines: `build-lbr6` (a few minutes), the five `harvest-L1` to `harvest-L5`
  together (about 5 minutes), `tally`, `lbr6-wide-200`, `lbr6-wide`, `sizes` and `sample`
  (minutes), then `"step":"parts"` with the number of shards to run;
- then the progress rises by one a shard finished: the turns first, 16 at a time, the largest
  first (each a few minutes to about an hour), then the three-way rivers (5 to 15 minutes
  each), then the two-player rivers (quick); then `merge`, `results`, `buckets` and
  `"event":"done"`;
- memory on `watch`'s line under about 60 GB (each shard holds the harvest's spots and one
  solve, about 1.3 GB at most a solve);
- artifacts growing (`s1b-menu-part-*.json`, `s1b-menu-summary.md`), no failed uploads;
- cost rising about $1.51 an hour;
- a restart after a preemption is normal (at most 10): the job finds its results on the disk,
  checks Mark 3, and runs again only the shards that were running.

**5. Stop and ask Kevin** if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run (then step 6 and step 7);
- no new step line for 30 minutes before `parts`, or no new progress line for 90 minutes during
  `parts` (16 shards run at once; a turn takes about an hour at most on the stand-in's times);
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if Mark 3 isn't the file expected, if the k200 folder lacks a table, if the machine's
  memory is under 64 GB, or if the config isn't the planned one; it exits 1 if a step fails);
- the machine's memory passes 100 GB.

**6. On finish** (`recover.log` ends with "finished: the run is done", or the cap stopped the
run, and `recover` has exited):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env artifacts --download ~/s1b-menu/results --only 's1b-menu-*'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-menu.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-menu/results/s1b-menu-* > ~/s1b-menu/sha256.txt && wc -l ~/s1b-menu/sha256.txt
```
The second gives the final cost line; `cleanup` deletes the machine and its disk and keeps the
bucket. Keep the bucket as it is.

**7. If the cap stopped the run** (no `"event":"done"`, `s1b-menu-summary.json` has
`"complete": false`): don't relaunch. Tell Kevin the rest is finished on the Mac at $0 with
`MAC.md`, "Finishing a run the cap stopped", from `~/s1b-menu/results`, and that it takes the
Mac for hours (the turns left, about 4 cores). Run it only if he says so.

**8. Report.** Write `~/s1b-menu/report.md` with:
- `~/s1b-menu/results/s1b-menu-summary.md`, verbatim (if the cap stopped the run, its last
  version: what was measured, the rest "pending");
- from `s1b-menu-summary.json`: `complete`, `merge`, and under `weighted`, `kept`, `menu`'s and
  `buckets`' `bb100`, `se_bb100` and `complete`, and `d_reading` verbatim;
- from `s1b-menu-plan.json`: Mark 3's sha256, which must equal
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` (the job refuses others,
  so a difference means something is wrong: say so first, in bold);
- `~/s1b-menu/sha256.txt` (every downloaded file's sha256);
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there) with the folder `~/s1b-menu/results`
zipped (`cd ~ && zip -q -r s1b-menu-results.zip s1b-menu`). Say that the run promotes and
changes nothing: it places S1b's wider menu (candidate (c)) and reads whether (d)(ii) is worth
building.
