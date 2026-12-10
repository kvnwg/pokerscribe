# (b) on R0, the judged run: launch brief (route B, two runs)

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message, **once Manager Fred has sent the launch message**,
which names Kevin's choice (S alone, or S and S_pf; 30,000 hands a table, PLAN.md's Amendment 2,
or another size he chose) and the two caps he set. It launches and watches two runs on rented 64-core machines, one after the other, then
writes their report. Every command starts with `cd ~/pokerscribe && `, so each one works on its
own in a new Terminal window.

The plan is `PLAN.md` in this folder ("The judged run", "The pilot's read", "Amendment 2"); the job is
`tools/s1b_r0s/job.py` (its docstring has every step). Where they differ from this brief, the
brief wins (it never raises a cap).

---

You are launching and watching the judged run of search on R0 (two cloud runs, each capped by
Kevin), then reporting them. Run 1, the **build run**, on a 64-core machine with 128 GB, takes
Mark 3 (`strategy-1024000000.bps`, 5.9 GB) from the `six-lean-1` run in the bucket, builds its
leaf tables (117.8 GB) and its preflop leaf tables (1.4 GB) and keeps both in the bucket; it
plays nothing. Run 2, the **play run**, on a 64-core machine with 512 GB, takes Mark 3 and the
two kept tables back, checks them and plays 30,000 hands (or Kevin's size) at each of seven practice
tables: Mark 3's blueprint against B0, the searcher S against the blueprint, and, if Kevin chose
it, S's preflop variant against the blueprint. The programs play only each other: nothing talks
to any poker site. Read only what a step below needs from
`docs/research/runs/s1b/r0_search/PLAN.md`.

| | Build run | Play run |
| --- | --- | --- |
| Settings | `~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env` | `~/.config/pokerscribe/cloud-s1b-r0s-judged.env` |
| Example | `docs/research/runs/s1b/r0_search/cloud-s1b-r0s-judged-build.env.example` | `docs/research/runs/s1b/r0_search/cloud-s1b-r0s-judged.env.example` |
| Run (machine `ps-<run>`) | `s1b-r0s-judged-build` | `s1b-r0s-judged` |
| Config | `judged-build.json` | `judged.json` |
| Machine | c4a-highcpu-64 (64 vCPUs, 128 GB), Spot, 320 GB disk | c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 320 GB disk |
| Reused | `six-lean-1`: `strategy-1024000000.bps` | the same, and from `s1b-r0s-judged-build`: `r0s-kept-*`, `s1b-r0s-leaf.json`, `s1b-r0s-pfleaf.json` |
| Folder on the Mac | `~/s1b-r0s-judged/build/` | `~/s1b-r0s-judged/results/` |

Kevin's choice decides the play run's arms, its hands and the two caps (`BUDGET_USD`). The
launch message names one row; use only that row's figures:

| Kevin's choice | `judged.json` comparisons | Hands a table | Build run cap | Play run cap | Central hours (build, play) | Central cost (the play run's) | Shards |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **S alone** | b, t | **30,000** | $8.40 | $9.60 | 4.4, 3.1 | $13.92 ($7.20) | 2,101 |
| **S and S_pf** | b, t, p | **30,000** | $8.40 | $17.60 | 4.4, 6.0 | $20.76 ($14.05) | 3,851 |
| S alone | b, t | 21,600 | $8.40 | $7.60 | 4.4, 2.3 | $12.02 ($5.31) | 1,513 |
| S and S_pf | b, t, p | 21,600 | $8.40 | $13.60 | 4.4, 4.4 | $16.95 ($10.24) | 2,773 |
| S alone | b, t | 36,000 | $8.40 | $11.60 | 4.4, 3.7 | $15.27 ($8.55) | 2,521 |
| S and S_pf | b, t, p | 36,000 | $8.40 | $21.60 | 4.4, 7.2 | $23.49 ($16.77) | 4,621 |

The build run's 4.4 hours are an upper bound (PLAN.md); prices at $1.537 and $2.342 an hour. A
size not in the table comes with its own row in the launch message.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The caps are Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after a cap stops a
  run.
- **Never download `r0s-kept-*`** (119 GB of internet egress, about $14 outside the cap, onto a
  Mac with little room). Every download below names `s1b-r0s-*` only.
- Never delete anything in the bucket: the kept tables stay in the build run's folder for the
  play run and for later runs (about $2.40 a month; Kevin deletes them).
- The play run starts only after the build run has finished, its kept tables are listed at
  their sizes (step 5) and its machine is deleted: the two machines never run at once (64 vCPUs
  each, a global quota of 72).
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`six-lean-1` is only read; the build run's folder is only read by the play run).
- Nothing is run again; the judged run is read once, by the manager (PLAN.md).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac. The job refuses (exit 2) unless the engine folder and
the Python files the comparison imports are exactly the ones its config names, so check both
configs here first, and that `judged.json`'s comparisons are Kevin's choice.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_r0s/job.py docs/research/runs/s1b/r0_search/judged.json docs/research/runs/s1b/r0_search/judged-build.json
cd ~/pokerscribe && python3 -m tools.s1b_r0s.job --sources engine | python3 -c 'import json, sys; m = json.load(sys.stdin); d = "docs/research/runs/s1b/r0_search/"; [print(f, "engine", m["engine"]["digest"] == c["engine"]["digest"], "python", m["python"] == c["python"]) for f in ("judged.json", "judged-build.json") for c in [json.load(open(d + f))["sources"]]]'
cd ~/pokerscribe && python3 -c 'import json; c = json.load(open("docs/research/runs/s1b/r0_search/judged.json")); print([x["name"] for x in c["comparisons"]], c["tables_run"]["hands"], sorted(c["agents"]))'
cd ~/pokerscribe && grep -c 'def upload_artifact_batch\|def get_files' tools/cloud/supervisor.py
```
The first must print nothing after the pull; the second all three files; the third
`judged.json engine True python True` and `judged-build.json engine True python True`; the
fourth the comparisons and hands of Kevin's row (`['b', 't']` or `['b', 't', 'p']`, then 30000
or his other size), with `S_pf` among the agents only if `p` is there; the fifth `3` (the
batched uploads and downloads, #236: without them the play run's thousands of small results
would take hours to go up and come down). Otherwise stop and ask Kevin (the config for his
choice or #236 isn't on main yet, main has changed the engine or the comparison since, or the
checkout has extra files under `engine/` or `app/`).

**2. The build run: checks before launch.** Every `tools.cloud` command below writes the
`--settings` flag out in full: zsh doesn't split `P="--settings ..."; cmd $P` into two words.
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Mark 3 is) with a small script that never prints the
  values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/r0_search/cloud-s1b-r0s-judged-build.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
- Put the build run's cap from the launch message ($8.40) in `BUDGET_USD`, and nothing else.
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888, Google's of 27 Nov 2026; keep it if he has
  none). If today's price makes the cap buy less than 4.9 hours (the central hours plus half an
  hour; the launch's dry run below prints it), stop and tell Kevin.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -x 'BUDGET_USD=8.40' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/r0_search/cloud-s1b-r0s-judged-build.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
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
- Both runs' folders in the bucket must be empty (these are their first machines), and the
  `six-lean-1` run must hold Mark 3 at its size (names not printed):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env) && for r in s1b-r0s-judged-build s1b-r0s-judged; do gcloud storage ls "gs://$B/runs/$r/" 2>/dev/null | wc -l; done
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/strategy-1024000000\.bps$/ {print $1}'
  ```
  The first must print `0` twice, the second `5881958696` (the job refuses another size, and
  checks the sha256 on the machine). Otherwise stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env leftovers`:
  write down every machine listed and its type. Either run's own machine listed: stop and ask
  Kevin (it was launched already). Any machine of more than 8 vCPUs: stop and tell Kevin the
  run waits (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an
  image: stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env check`
  must end with "all checks passed". **The binding line is the global one:** the quota lines
  must include `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and
  "CPUS_ALL_REGIONS has room for 64 vCPUs". That line missing, a FIX line on it, or a limit
  other than 72: stop and tell Kevin the run waits. One C4A line must show room for 64 vCPUs
  as well: "C4A CPU quota in us-central1 has room for 64 vCPUs", or "... is N, room for 64
  vCPUs if no other C4A machine runs (usage not read)" with N at least 64 plus the CPUs of every
  live C4A machine you wrote down. Less, or a FIX line on it: stop and tell Kevin the run waits.
  The machine-type line must show c4a-highcpu-64 with 128 GB.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env launch --dry-run`
  must show: "bundle ... (build mode, about 148 MB): config/judged-build.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, about 216 trainer file(s) under files/" (the
  size and count a little different if main has moved); a machine `c4a-highcpu-64`, `SPOT`,
  with `boot-disk-size=320GB`, `hyperdisk-balanced`, `provisioned-iops=4000` and
  `provisioned-throughput=1000` in its gcloud line; "price $1.5374/h (machine $1.4459, IP
  $0.0025, disk $0.0890)" (a little different with today's Spot price); "cap $8.40 buys about
  5.5 h"; and "GCE stops it after 5h27m49s of running" (about that). Otherwise stop and ask
  Kevin.

**3. The build run: launch.** Tell Kevin first: "The judged run's build run: the leaf tables at
16M deals, about 4.4 hours at most (an upper bound), about $6.71 at $1.54 an hour, capped at
$8.40. The play run follows it."
```
cd ~/pokerscribe && mkdir -p ~/s1b-r0s-judged && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env recover 2>&1 | tee -a ~/s1b-r0s-judged/recover-build.log
```

**4. The build run: watch** every 30 minutes, not more often (it is long and quiet):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env logs -n 5
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env logs --supervisor -n 5
cd ~/pokerscribe && tail -5 ~/s1b-r0s-judged/recover-build.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 5 to 25 minutes: boot, the Rust build of `search`, the k200 tables, the pinned wheel
  (treys), then `reusing` Mark 3 (5.9 GB) in the logs (the pilot took about 5 minutes);
- in the supervisor's log soon after `"event":"started"`: the job's small records going up,
  `uploaded artifacts/s1b-r0s-job.json (N bytes, S s)` and the like, several with the same
  seconds (they go up together: #236's first real use). Write the first few down;
- then the job's lines: `"event":"started"`, `"step":"sources"` done, `"step":"bindings"` done,
  `"step":"leaf"` running, then **nothing new for about 4 hours** while the leaf tables are
  built at 16M deals (4.3 hours projected from the pilot, an upper bound; the build's own lines
  go to `s1b-r0s-leaf.err`), `"step":"leaf"` done, `"step":"leaf-keep"` running and done (the
  sha256 of 117.8 GB, a few minutes), `"step":"pfleaf"` running and done (under a minute in the
  pilot), `"step":"pfleaf-keep"` done, then `"step":"pool"` with 0 shards and `"event":"done"`;
- in the supervisor's log, after `leaf-keep`: `uploaded artifacts/r0s-kept-strategy-1024000000.bps.leaf (117757797624 bytes, N s)`
  once (write down N), and the same for `.pfleaf` at 1360316604 bytes. Nothing this size has gone
  through the pipeline before. The run ends only after these uploads;
- memory on `watch`'s line under about 30 GB used (the build's private peak was 8.4 GB in the
  pilot; the page cache isn't counted as used);
- cost rising about $1.54 an hour;
- a restart after a preemption is normal (at most 10): the job finds its records on the disk,
  checks Mark 3 again and goes on with the leaf build from its parts.

**Stop and ask Kevin** if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run. **Then don't `cleanup`**: the leaf's parts are on the
  stopped machine's disk, and what to do with them is Kevin's decision;
- no new job line for 5.5 hours after `"step":"leaf"` running (the cap stops the run before
  that), or for 45 minutes at any other time;
- a crash, an error, "refused" or a WARNING appears (the job refuses, exit 2, if Mark 3 isn't
  the file expected, if the engine or the comparison's files aren't the launch commit's, if the
  k200 tables aren't their sizes, if the disk has under 250 GB free before the leaf build, or if
  the config isn't the planned one; it exits 1 if a build fails);
- an upload of `r0s-kept-*` fails ("upload of artifact ... failed") or the kept leaf tables'
  `uploaded` line appears twice;
- "upload of N artifacts failed" appears three times in a row, or no `uploaded artifacts/s1b-r0s-`
  line by 30 minutes after `"event":"started"` (the batched upload isn't working with the real
  gcloud: the play run must not start until it is fixed);
- the machine's memory passes 110 GB.

**5. The build run: on finish** (`recover-build.log` ends with "finished: the run is done", and
`recover` has exited). First the kept tables and the two records in the bucket, at their sizes
(names not printed):
```
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env) && gcloud storage ls -l "gs://$B/runs/s1b-r0s-judged-build/artifacts/" | awk '/(r0s-kept-|s1b-r0s-leaf\.json|s1b-r0s-pfleaf\.json)/ {n = split($NF, p, "/"); print $1, p[n]}'
```
It must print `117757797624 r0s-kept-strategy-1024000000.bps.leaf`,
`1360316604 r0s-kept-strategy-1024000000.bps.pfleaf`, and a line each for `s1b-r0s-leaf.json`
and `s1b-r0s-pfleaf.json` (the two records went up batched, #236). Anything missing or another size: stop and ask Kevin, and don't
`cleanup` (the disk still holds the tables). Then:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env artifacts --download ~/s1b-r0s-judged/build --only 's1b-r0s-*'
cd ~/pokerscribe && python3 -c 'import json, os; d = os.path.expanduser("~/s1b-r0s-judged/build/"); [print(k, r["state"], r["deals"], r["seed"], r["bytes"], r["kept"]["name"], r["kept"]["sha256"][:12]) for k in ("leaf", "pfleaf") for r in [json.load(open(d + "s1b-r0s-" + k + ".json"))]]'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env leftovers
```
The second must print `leaf done 16000000 1301831 117757797624 r0s-kept-...leaf <12 hex>` and
`pfleaf done 20000 1301832 1360316604 r0s-kept-...pfleaf <12 hex>`; other deals or seeds: stop
and ask Kevin (the play run would refuse them). The third gives the build run's final cost line.
`cleanup` deletes the machine and its disk and keeps the bucket, the kept tables in it. The
leftovers must list no machine of this run.

**6. The play run: checks before launch.** As step 2, with the play run's files:
- If `~/.config/pokerscribe/cloud-s1b-r0s-judged.env` is missing: the same script as step 2
  with `F=~/.config/pokerscribe/cloud-s1b-r0s-judged.env` and the play run's example
  (`cloud-s1b-r0s-judged.env.example`). It prints `filled 3`.
- Put the play run's cap from the launch message (Kevin's row) in `BUDGET_USD`, and nothing
  else.
- Ask Kevin for today's Spot price of c4a-highmem-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $2.2508, Kevin's figure of 5 Dec 2026; keep it if he has
  none). If today's price makes the cap buy less than the play run's central hours plus half an
  hour (3.6 hours for S alone at 30,000 hands, 6.5 with S_pf; 2.8 and 4.9 at 21,600; 4.2 and 7.7
  at 36,000), stop and tell Kevin.
- The three checks of step 2's "without printing values", with
  `F=~/.config/pokerscribe/cloud-s1b-r0s-judged.env`, the play run's example in the `diff`, and
  the `BUDGET_USD` line of Kevin's row in the first (for example `grep -x 'BUDGET_USD=5.60' $F`).
  They must print `3` and the `BUDGET_USD` line, then `same`, then three `same` lines.
- `leftovers` and `check` as in step 2, with the play run's settings: no machine of more than
  8 vCPUs (the build run's is deleted), "all checks passed", the same quota lines, and the
  machine-type line c4a-highmem-64 with 512 GB.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env launch --dry-run`
  must show "bundle ... config/judged.json ..."; a machine `c4a-highmem-64`, `SPOT`, with
  `boot-disk-size=320GB`, `hyperdisk-balanced`, `provisioned-iops=4000` and
  `provisioned-throughput=1000`; "price $2.3423/h (machine $2.2508, IP $0.0025, disk $0.0890)"
  (a little different with today's Spot price); and the cap of Kevin's row, which buys about
  4.1 h ($9.60), 7.5 h ($17.60), 3.2 h ($7.60), 5.8 h ($13.60), 5.0 h ($11.60) or 9.2 h ($21.60).
  Otherwise stop and ask Kevin.

**7. The play run: launch.** Tell Kevin first: "The judged run's play run: [S alone, or S and
S_pf] at [the row's hands] hands a table, about [the row's play hours] hours, about [the row's
play run cost] at $2.34 an hour, capped at [Kevin's play cap]." (At 30,000: 3.1 hours and $7.20
for S alone, 6.0 hours and $14.05 with S_pf.)
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env launch
```
Then ask Kevin to stop the build run's `recover` window if it is still open (it exited at the
end) and to run in a second Terminal window, the Mac on power and awake:
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env recover 2>&1 | tee -a ~/s1b-r0s-judged/recover-play.log
```

**8. The play run: watch** every 15 minutes:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env logs -n 5
cd ~/pokerscribe && tail -5 ~/s1b-r0s-judged/recover-play.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 10 to 30 minutes: boot, the Rust build, the k200 tables, the wheel, then in the
  logs `reusing strategy-1024000000.bps`, `reusing r0s-kept-strategy-1024000000.bps.leaf
  (117757797624 bytes) from run s1b-r0s-judged-build`, the `.pfleaf` and the two records (119
  GB from the bucket, a few minutes; `watch` may say there has been no report for a while
  meanwhile: not a stop before 30 minutes);
- then the job's lines: `"event":"started"`, `"step":"sources"` done, `"step":"bindings"` done,
  and **no `"step":"leaf"` line**: the job checks the kept tables' sha256 (a few minutes, no
  line) and links them, building nothing. Then `"step":"speed-record"`, `"step":"warm"` done
  (its `bytes` about 125 GB, seconds to a few minutes), then `"step":"pool"` with the shards of
  Kevin's row (the table above);
- then the progress rises by one a shard finished: the blueprint against B0 first (a few
  minutes each), then S, then (if in) its preflop variant, minutes each, the stations, nits and
  fish tables the slowest. All 64 slots run at once (the job reserves 5 GB for each S shard);
- memory on `watch`'s line ("machine ... of 512 used") under about 340 GB;
- artifacts growing (`s1b-r0s-*.json`, `.out`, `.err`), in groups (#236): `watch`'s artifacts
  count about four times the shards done plus a few. No failed uploads, none of `r0s-kept-*`;
- cost rising about $2.34 an hour;
- a shard that fails once is run again ("attempt 1 exited with status ..." in the logs): write
  each down;
- a restart after a preemption is normal (at most 10): the job finds its results on the disk,
  checks Mark 3 again and runs again only the shards that were running.

**9. Stop and ask Kevin** if:
- **a `"step":"leaf"` or `"step":"pfleaf"` line with `"state":"running"` appears**: the job is
  building the tables instead of linking the build run's (a kept table that isn't its record's).
  Run `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env stop`
  at once, then ask Kevin;
- `recover` exits before the run is done, or the cap stops the run (then steps 10 and 11);
- no new job line for 45 minutes before `"step":"pool"`, or no new progress line for 30 minutes
  after it;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, as in the build run, and also if a reused record is of another build: "is the record of
  another build");
- a shard fails twice (a second "attempt 2 exited" line for the same shard): the job records
  it, goes on with the others (a restart too) and exits 2 at the end, naming it. Tell Kevin at
  once and let the run finish;
- more than three "attempt 1 exited" lines (something systematic);
- `watch`'s artifacts count trails four times the shards done by more than 1,000 for 30 minutes
  (the uploads are falling behind; tell Kevin and keep watching);
- the machine's memory passes 470 GB.

**10. The play run: on finish** (`recover-play.log` ends with "finished: the run is done", or
the cap stopped the run, and `recover` has exited):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env artifacts --only 's1b-r0s-*' | head -1
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env artifacts --download ~/s1b-r0s-judged/results --only 's1b-r0s-*'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-r0s-judged/build/s1b-r0s-* ~/s1b-r0s-judged/results/s1b-r0s-* > ~/s1b-r0s-judged/sha256.txt && wc -l ~/s1b-r0s-judged/sha256.txt
```
The first gives the count and size of what the download fetches (about 8,400 files and 50 MB
for S alone at 30,000 hands, 15,400 and 75 MB with S_pf; if it says GB, stop and ask Kevin). The
download takes them 500 to a gcloud call (#236): minutes, not hours. The third gives the play run's final cost line; `cleanup` deletes the
machine and its disk and keeps the bucket. Keep the bucket as it is.

**11. If a cap stopped a run** (no `"event":"done"`, its `s1b-r0s-summary.json` has
`"complete": false`): don't relaunch or resume. For the build run, step 4 says what to keep.
For the play run, the shards done are what the run measured; the manager reads them by the
plan's prefix rule.

**12. Report.** Write `~/s1b-r0s-judged/report.md` with, for each run:
- from `s1b-r0s-summary.json`: `complete`, `shards` (planned, done, failed), `peak_bytes`,
  `peak_private_bytes`, `least_available_bytes`, `machine`, `warm` (the play run's), `pool`,
  `expected_private_bytes`, and for `builds.leaf` and `builds.pfleaf` their `seconds`,
  `cpu_seconds`, `bytes` and `kept` (name and sha256);
- for the play run, from `s1b-r0s-summary.json`, `by_comparison_table`, as a table: each row's
  `done`, `hands`, `cpu_seconds`, `max_private_bytes`, `major_faults` and `max_major_faults`. If
  a `t-` or `p-` row's `max_major_faults` is over 5,000, say so first, in bold (the shards read
  the disk);
- from each run's `s1b-r0s-sources.json`: Mark 3's sha256, which must equal
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` (say so first, in bold, if
  not);
- the kept tables' upload lines (bytes and seconds) and the play run's `reusing` lines;
- `~/s1b-r0s-judged/sha256.txt` (every downloaded file's sha256);
- each run's final cost line, and the two added up against Kevin's two caps;
- the leftovers after each cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, retried shards, warnings, what Kevin
  decided), and the time each phase started;
- each run's launch and end times, and `git rev-parse --short HEAD`.

Don't read the comparisons' results or add them up: the manager's session reads the shards with
`tools/s1b_r0s/read.py`, once. Check the file for any project, bucket or account name, then
tell Kevin it is ready to send to the manager session with the folder zipped
(`cd ~ && zip -q -r s1b-r0s-judged.zip s1b-r0s-judged`). Say that the judged run measures how
much of the lab's search gain transfers to Mark 3 at the seven training tables; it promotes
nothing.
