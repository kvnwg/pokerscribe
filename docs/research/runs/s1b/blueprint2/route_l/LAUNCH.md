# S1b Route L: launch brief (A0, then Route L)

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`, as the judged run's
was (`../../r0_search/LAUNCH_JUDGED.md`). Kevin pastes everything below the line as one message
once all of these hold:
- the PR that adds this file has merged into main (step 1 checks it);
- the free check has read clean (`../PLAN.md` section 8; its entry in
  `docs/research/experiments.md`);
- the independent review of the plan, the job and reader, and the leaf build's path on a merged
  tree has been answered (`../PLAN.md` section 9, safeguard 4);
- Kevin has approved Route L's cap ($180, or $100 with the last stage at 16,384M) and decided the
  per-dollar part of the curve rule (kept or waived), decisions 2 and 4 of `../PLAN.md` section 5.

A0's cap ($4.80) is a small run, pre-authorized once the quota is free; this brief runs it on
the c4a-highcpu-64 of decision 3's default. Every command is one copy-paste Terminal line starting
with `cd ~/pokerscribe && `, so each works on its own in a new Terminal window, and each check
says what it must print: Kevin can also run the steps himself, in order.

The plan is `../PLAN.md` (sections 4, 6, 7, 9 and 11); the job is `tools/s1b_bp2/job.py` (its
docstring has every step) and its reader `tools/s1b_bp2/read.py`; the dry run is
`dry_run/README.md`. Where they differ from this brief, the brief wins (it never raises a cap).

---

You are launching and watching two cloud runs, each capped by Kevin, then reporting them.
Run 1, **A0**, on a 64-core machine with 128 GB, takes Mark 3's three strategy files
(`strategy-1024000000.bps`, the base R+; `strategy-2048000000.bps`; `strategy-4096000000.bps`;
5.9 GB each) from the `six-lean-1` run in the bucket and plays them against each other at seven
practice tables, with two exploiter programs and an arena; it trains nothing. Run 2, **Route L**,
on a 64-core machine with 512 GB, trains a new six-player blueprint from scratch (`six-lean` with
merged limps), pauses at each stage file to play it against R+ the same way (at 4,096M also
against Mark 3's 4,096M file, reusing A0's exploiter rows against R+), and goes on or stops by
the plan's pre-registered rules, then runs BR6 on the result. The programs play only each other:
nothing talks to any poker site. Read only what a step below needs from
`docs/research/runs/s1b/blueprint2/PLAN.md`.

| | A0 | Route L |
| --- | --- | --- |
| Settings | `~/.config/pokerscribe/cloud-s1b-bp2-a0.env` | `~/.config/pokerscribe/cloud-s1b-bp2-route-l.env` |
| Example | `docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-a0.env.example` | `docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-route-l.env.example` |
| Run (machine `ps-<run>`) | `s1b-bp2-a0` | `s1b-bp2-route-l` |
| Config | `a0.json` | by Kevin's decisions (step 6): `route-l.json`, `route-l-waived.json`, `route-l-to16384.json` or `route-l-to16384-waived.json` |
| Machine | c4a-highcpu-64 (64 vCPUs, 128 GB), Spot, 100 GB disk | c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 500 GB disk |
| Reused | `six-lean-1`: the three files | `six-lean-1`: `strategy-1024000000.bps`, `strategy-4096000000.bps`; `s1b-bp2-a0`: `s1b-bp2-r-fr-*`, `s1b-bp2-r-wr-*` |
| Folder on the Mac | `~/s1b-bp2/a0/` | `~/s1b-bp2/route-l/` |
| At the end, at a preemption and at the time limit | the machine and its disk are deleted | the same |

| | A0 | Route L |
| --- | --- | --- |
| Cap (`BUDGET_USD`) | **$4.80** (already in the example) | **$180** or **$100**, Kevin's (step 6) |
| Price (the examples' Spot prices) | $1.513 an hour | $2.362 an hour |
| Central | 1.5 hours, about $2.3 | stop at 16,384M: about 25 hours, about $58 |
| Range | | 8,192M about $35; slow to 32,768M about 64 hours, $150 |
| Shards | 2,460 | 700 at 2,048M, 2,200 at 4,096M, 800 at each later stage |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The caps are Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after a cap or a
  rule stops a run.
- **Never download a strategy file or a checkpoint** (`route-l-*.bps`, `strategy-*.bps`,
  `*.ckpt`: 14.7 GB, 5.9 GB and 88 GB of internet egress, outside the cap, onto a Mac with little
  room). Every download below names `s1b-bp2-*` or `stages.jsonl` only.
- Never delete anything in the bucket: Route L's stage files are the next run's input (the final
  reading and the leaf build, a separate brief), and its checkpoints stay until Kevin decides.
- Route L starts only after A0 has finished, its rows against R+ are listed (step 5) and its
  machine is gone: the two machines never run at once (64 vCPUs each, a global quota of 72), and
  Route L's 4,096M reading needs A0's rows.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`six-lean-1` and `s1b-bp2-a0` are only read).
- The readings are the job's, by the frozen reader, once. Don't read or add up their figures:
  the manager's session reports them. Write down each reading's decision line (`continue` or
  `stop`) and its time.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**0. Kevin's decisions.** Ask Kevin, and write the answers down: Route L's cap ($180 or $100) and
the per-dollar part of the curve rule (kept, the default, or waived). They pick Route L's config:

| Cap | Per-dollar part | `TRAINER_CONFIG` (in `docs/research/runs/s1b/blueprint2/route_l/`) | `BUDGET_USD` |
| --- | --- | --- | --- |
| $180 | kept | `route-l.json` | `180` |
| $180 | waived | `route-l-waived.json` | `180` |
| $100 | kept | `route-l-to16384.json` | `100` |
| $100 | waived | `route-l-to16384-waived.json` | `100` |

If Kevin hasn't approved a Route L cap, run A0 only (steps 1 to 5) and stop there.

**1. Pull.** Nothing is built on the Mac. The job refuses (exit 2) unless the engine folder and
the Python files it runs are exactly the ones its config names, so check every config here first.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_bp2/job.py tools/s1b_bp2/read.py docs/research/runs/s1b/blueprint2/route_l/
cd ~/pokerscribe && python3 -m tools.s1b_bp2.job --sources engine | python3 -c 'import json, sys; m = json.load(sys.stdin); d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, "engine", m["engine"]["digest"] == c["engine"]["digest"], "python", m["python"] == c["python"]) for f in ("a0.json", "route-l.json", "route-l-waived.json", "route-l-to16384.json", "route-l-to16384-waived.json") for c in [json.load(open(d + f))["sources"]]]'
cd ~/pokerscribe && python3 -c 'import json; d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, [s["label"] for s in c["stages"]], c["rules"]["per_dollar_waived"], c["training"]["trainer"]["spec"]["limp"], c["training"]["trainer"]["spec"]["training"]["seed"]) for f in ("route-l.json", "route-l-waived.json", "route-l-to16384.json", "route-l-to16384-waived.json") for c in [json.load(open(d + f))]]'
cd ~/pokerscribe && shasum -a 256 tools/s1b_bp2/read.py
```
The first must print nothing after the pull; the second the two files, and the folder with
`a0.json`, the four Route L configs and the two examples; the third `engine True python True`
for each of the five configs; the fourth
`route-l.json ['s2048', 's4096', 's8192', 's16384', 's32768'] False merged 1302921`,
`route-l-waived.json` the same with `True`, `route-l-to16384.json ['s2048', 's4096', 's8192',
's16384'] False merged 1302921` and `route-l-to16384-waived.json` the same with `True`; the
fifth the frozen reader, `f84b88be18bac386213bbe2be0c05995cbd2ef8d2923fac06922799df14d10d6  tools/s1b_bp2/read.py`. Otherwise stop and ask Kevin
(the PR isn't on main yet, main has changed the engine or these Python files since the configs
were written, or the checkout has extra files under `engine/`, `app/` or `tools/`).

**2. A0: checks before launch.** Every `tools.cloud` command below writes the `--settings` flag
out in full: zsh doesn't split `P="--settings ..."; cmd $P` into two words.
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Mark 3 is) with a small script that never prints the
  values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-a0.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-a0.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
- The example already holds Kevin's cap for A0, `BUDGET_USD=4.80`; change nothing else than below.
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888, Google's of 27 Nov 2026; keep it if he has
  none). If today's price makes the cap buy less than 2.5 hours (the launch's dry run below
  prints it), stop and tell Kevin.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-a0.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -x 'BUDGET_USD=4.80' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-a0.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-a0.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-a0.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  They must print `3` and the `BUDGET_USD` line, then `same`, then three `same` lines. Anything
  else: stop and ask Kevin.
- The bucket tables Mark 3 was trained with (Phase 6's, 138 MB). The job refuses other sizes or
  sha256s:
  ```
  cd ~/pokerscribe && ls -l ~/abstraction/k200
  ```
  It must list `flop.abs` at 1449675 bytes, `turn.abs` at 14289343 and `river.abs` at
  123332276. Missing, empty or other sizes: stop and ask Kevin. Other files there are uploaded
  too (harmless, but write them down).
- **Mark 3's run folder** (`../PLAN.md` section 11, "Not verified, for Kevin's listing"). Both
  runs' folders must be empty (these are their first machines), and `six-lean-1` must hold the
  three files at their sizes (names not printed):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && for r in s1b-bp2-a0 s1b-bp2-route-l; do gcloud storage ls "gs://$B/runs/$r/" 2>/dev/null | wc -l; done
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(1024|2048|4096)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/checkpoints/" | awk '/\.ckpt$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The first must print `0` twice. The second must print `strategy-1024000000.bps 5881958696`,
  `strategy-2048000000.bps 5881958696` and `strategy-4096000000.bps 5881958700` (the configs
  name these sizes; the job checks R+'s sha256 and records the other two's). The third lists
  Mark 3's checkpoints: write them down for the report (nothing here uses them; A1 would need
  the 4,096M one). If the 2,048M or the 4,096M file is missing or another size, stop and tell
  Kevin: the plan's fallback (A0 on 2,048M only, M4's direct reading against R+) needs other
  configs, which are not written yet.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env leftovers`:
  write down every machine listed and its type. Either run's own machine listed: stop and ask
  Kevin (it was launched already). Any machine of more than 8 vCPUs: stop and tell Kevin the
  run waits (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an
  image: stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env check`
  must end with "all checks passed". **The binding line is the global one:** the quota lines
  must include `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and
  "CPUS_ALL_REGIONS has room for 64 vCPUs". That line missing, a FIX line on it, or a limit
  other than 72: stop and tell Kevin the run waits. One C4A line must show room for 64 vCPUs
  as well: "C4A CPU quota in us-central1 has room for 64 vCPUs", or "... is N, room for 64
  vCPUs if no other C4A machine runs (usage not read)" with N at least 64 plus the CPUs of every
  live C4A machine you wrote down. Less, or a FIX line on it: stop and tell Kevin the run waits.
  The machine-type line must show c4a-highcpu-64 with 128 GB.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env launch --dry-run`
  must show: "bundle ... (build mode, about 148 MB): config/a0.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, about 222 trainer file(s) under files/" (the
  size and count a little different if main has moved); a machine `c4a-highcpu-64`, `SPOT`,
  with `--instance-termination-action=DELETE`, `boot-disk-size=100GB`, `hyperdisk-balanced`,
  `--boot-disk-auto-delete`, `--scopes=storage-rw,compute-rw`, `provisioned-iops=4000` and
  `provisioned-throughput=1000` in its gcloud line; "price $1.5133/h (machine $1.4459, IP
  $0.0025, disk $0.0649)" (a little different with today's Spot price); "cap $4.80 buys about
  3.2 h"; and "GCE deletes it after 3h10m18s of running" (about that). Otherwise stop and ask
  Kevin.

**3. A0: launch.** Tell Kevin first: "A0: Mark 3's 4,096M and 2,048M files against R+ at the
seven tables, with the two exploiters and the arena, about 1.5 hours, about $2.3 at $1.51 an
hour, capped at $4.80. Route L follows it."
```
cd ~/pokerscribe && mkdir -p ~/s1b-bp2 && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop makes a new machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env recover 2>&1 | tee -a ~/s1b-bp2/recover-a0.log
```

**4. A0: watch** every 15 minutes:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env logs -n 5
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env logs --supervisor -n 5
cd ~/pokerscribe && tail -5 ~/s1b-bp2/recover-a0.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 10 to 25 minutes: boot, the Rust build of `blueprint`, the k200 tables, the pinned
  wheel (treys), then `reusing` the three Mark 3 files (17.6 GB) in the logs;
- then the job's lines: `{"event":"started",...,"kind":"readings","phase":"launch"}`,
  `"step":"sources"` done, `"step":"bindings"` running and done, `"step":"lbr6"` running and
  done (two Rust builds, a few minutes each), then
  `{"cores":64,"event":"step","shards":2460,"step":"reading-r"}`;
- then `{"event":"reading","shards":2460,"shards_done":N}` rising: the tables (2,100 shards), the
  exploiters (300) and the arena (60), in an order the job picks;
- at the end `{"decision":null,...,"state":"read","step":"reading-r"}`, then
  `{"event":"done","outcome":...}`; in the supervisor's log `run done: the trainer finished` and
  `deleting this machine and its disk: run done`;
- memory on `watch`'s line under about 100 GB of 128;
- cost rising about $1.51 an hour;
- a shard that fails once is run again ("attempt 1 exited with status ..." in the logs): write
  each down;
- a preemption is normal (at most 10): the machine is deleted, `recover` makes a new one (in any
  of the four zones), which takes the done shards back from the bucket and runs only the rest.

**Stop and ask Kevin** if:
- `recover` exits before the run is done, or the cap stops the run (then step 5's downloads, and
  tell Kevin: Route L waits for him, since its 4,096M reading needs A0's rows);
- no new job line for 45 minutes before `"step":"reading-r"`, or no new reading line for 30
  minutes after it;
- a crash, an error, "refused" or a WARNING appears (the job refuses, exit 2, if a Mark 3 file
  isn't its size, R+ isn't its sha256, the engine or the Python files aren't the launch commit's,
  the k200 tables aren't theirs, or the config isn't the planned one; it exits 1 if a build
  fails);
- a shard fails twice (a second "attempt 2 exited" line for the same shard): the job records
  it, goes on with the others and exits 2 at the end, naming it. Tell Kevin at once and let the
  run finish;
- more than three "attempt 1 exited" lines (something systematic);
- the machine's memory passes 115 GB.

**5. A0: on finish** (`recover-a0.log` ends with "finished: the run is done", and `recover` has
exited). First A0's rows against R+, which Route L reuses (names not printed):
```
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && for c in fr wr; do gcloud storage ls "gs://$B/runs/s1b-bp2-a0/artifacts/s1b-bp2-r-$c-*.done.json" | wc -l; done
```
It must print `40` and `60`. Then:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env artifacts --only 's1b-bp2-*' | head -1
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env artifacts --download ~/s1b-bp2/a0 --only 's1b-bp2-*'
cd ~/pokerscribe && python3 -c 'import json, os; d = os.path.expanduser("~/s1b-bp2/a0/"); s = json.load(open(d + "s1b-bp2-summary.json")); f = json.load(open(d + "s1b-bp2-files.json")); print(s["complete"], s["kind"], s["phase"]); [print(k, v["bytes"], v["sha256"][:12]) for k, v in sorted(f.items())]'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-a0.env leftovers
```
The first gives the count and size of what the download fetches (about 7,400 files and tens of
MB; if it says GB, stop and ask Kevin). The third must print `True readings launch`, then the
three files with their sizes and the first 12 hex digits of their sha256s (R+'s
`0b20bc0bfff9`); anything else: stop and ask Kevin. The fourth gives A0's final cost line. The
machine deleted itself; `cleanup` finds nothing to delete or deletes what is left, and keeps the
bucket. The leftovers must list no machine of this run.

**6. Route L: checks before launch.** As step 2, with Route L's files:
- If `~/.config/pokerscribe/cloud-s1b-bp2-route-l.env` is missing: the same script as step 2
  with `F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env` and Route L's example
  (`cloud-s1b-bp2-route-l.env.example`). It prints `filled 3`.
- Kevin's cap and config (step 0): the example has `BUDGET_USD=180` and `route-l.json`. For
  $180 with the per-dollar part waived, set `TRAINER_CONFIG` to `route-l-waived.json` (same
  folder); for $100, set `BUDGET_USD=100` and `TRAINER_CONFIG` to `route-l-to16384.json` or
  `route-l-to16384-waived.json`. Change nothing else than below.
- Ask Kevin for today's Spot price of c4a-highmem-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $2.2508, Kevin's figure of 5 Dec 2026; keep it if he has
  none). If today's price makes the cap buy less than 64 hours with $180 (the slow case to
  32,768M) or 35 hours with $100 (the slow case to 16,384M), stop and tell Kevin.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -E '^(BUDGET_USD|TRAINER_CONFIG)=' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD|TRAINER_CONFIG)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-route-l.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  They must print `3`, then the `BUDGET_USD` and `TRAINER_CONFIG` lines, which must be a row of
  step 0's table and Kevin's choice, then `same`, then three `same` lines. Anything else: stop
  and ask Kevin.
- `ls -l ~/abstraction/k200` as in step 2.
- Route L's folder in the bucket must still be empty:
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-route-l/" 2>/dev/null | wc -l
  ```
  It must print `0`.
- `leftovers` and `check` as in step 2, with Route L's settings: no machine of more than 8 vCPUs
  (A0's is gone), "all checks passed", the same quota lines, and the machine-type line
  c4a-highmem-64 with 512 GB.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env launch --dry-run`
  must show "bundle ... config/<the config of step 0> ..."; a machine `c4a-highmem-64`, `SPOT`,
  with `--instance-termination-action=DELETE`, `boot-disk-size=500GB`, `hyperdisk-balanced`,
  `--boot-disk-auto-delete`, `--scopes=storage-rw,compute-rw`, `provisioned-iops=4000` and
  `provisioned-throughput=1000`; "price $2.3621/h (machine $2.2508, IP $0.0025, disk $0.1088)"
  (a little different with today's Spot price); and "cap $180.00 buys about 76.2 h" with "GCE
  deletes it after 3d4h12m15s of running" (about that), or with $100 "cap $100.00 buys about
  42.3 h". Otherwise stop and ask Kevin.

**7. Route L: launch.** Tell Kevin first: "Route L: six-lean with merged limps trained from
scratch on a 512 GB machine, read at 2,048M, 4,096M and each doubling by the plan's rules. The
central stop is at 16,384M after about 25 hours and $58 at $2.36 an hour; capped at $<cap>. The
first 30 minutes are the calibration: a speed, memory or checkpoint far off the plan ends the
run for about $2.5."
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env launch
```
Then ask Kevin to close A0's `recover` window if it is still open (it exited at the end) and to
run in a second Terminal window, the Mac on power and awake for the next one to three days:
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env recover 2>&1 | tee -a ~/s1b-bp2/recover-route-l.log
```
If the Mac sleeps or `recover` stops, a preempted machine is deleted and nothing bills; the run
waits until `recover` runs again (the same command).

**8. Route L: watch** every 30 minutes (it is long and mostly quiet):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env logs -n 5
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env logs --supervisor -n 5
cd ~/pokerscribe && tail -5 ~/s1b-bp2/recover-route-l.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 10 to 30 minutes: boot, the Rust build of `blueprint`, the k200 tables, the wheel,
  then `reusing` R+ and Mark 3's 4,096M file (11.8 GB) and A0's 100 exploiter shards (their
  small files) in the logs;
- then the job's lines: `{"event":"started",...,"kind":"route-l","phase":"launch"}`,
  `"step":"sources"` done, the `bindings` and `lbr6` builds (a few minutes each), then
  `s1b-bp2: training: ... --config .../s1b-bp2-trainer-2048000000.json ...` and the trainer's
  `{"event":"started",...,"stages":[1024000000,2048000000],"target_iterations":2048000000,"threads":64}`;
- **the calibration**, 30 minutes into training: `s1b-bp2: calibration: 1800 s of training,
  asking the trainer to save and stop`, the trainer's `{"event":"saved on SIGTERM",...}` (an 88
  GB checkpoint), then `{"checkpoint_seconds":C,"event":"step","iterations_per_second":S,
  "passes":true,"resident_gb":G,"step":"calibration"}` and the trainer `resumed`. Write down S,
  G and C: the plan's central speed is 241,000 a second (slow 176,000; the stop is under
  141,000), resident memory about 90 GB (the stop is over 110), a checkpoint about 2 minutes (the
  stop is over 300 s). With `"passes":false` the job ends the run by the plan (about $2.5): the
  machine deletes itself; go to step 9 and tell Kevin;
- then a trainer progress line every 45 minutes (iterations, iterations a second,
  `save_seconds`: each is a checkpoint) and in the supervisor's log
  `uploaded checkpoints/...-checkpoint.ckpt (about 88000000000 bytes, N s)` after each: write the
  first few N down;
- **stage files**: the trainer's `{"event":"stage",...,"strategy":"route-l-<iterations>.bps",...}`
  at 1,024M (about 1.2 hours of training at the central speed) and at each doubling, each
  followed by `uploaded artifacts/route-l-<iterations>.bps (about 14660000000 bytes, N s)`;
- **the readings**: after the 2,048M file, `{"event":"step","file":"route-l-2048000000.bps",
  "state":"done","step":"stage-s2048"}`, then `{"cores":64,"event":"step","shards":700,
  "step":"reading-s2048"}` and the reading lines rising, then
  `{"decision":"continue",...,"state":"read","step":"reading-s2048"}` (M2 always continues) and
  training again. At 4,096M the same with 2,200 shards (the direct reading against Mark 3's
  4,096M file is the longest part), then a decision. At 8,192M and after, 800 shards and a
  decision. Write each decision and its time down; nothing else of the reading;
- **at a stop** (a `"decision":"stop"` line, or the last stage): BR6 on the result,
  `"step":"br6-seat0"` running and done through `"step":"br6-seat5"` (about 1.4 hours in all),
  then `{"event":"done","outcome":...}`, `run done: the trainer finished` and `deleting this
  machine and its disk: run done` in the supervisor's log. After a stop at 4,096M (the M4 rule)
  there is no BR6;
- memory on `watch`'s line ("machine ... of 512 used"): about 90 to 110 GB in training, up to
  about 130 GB while a stage file is written, up to about 250 GB in a reading;
- cost rising about $2.36 an hour;
- a preemption is normal (at most 10): the machine is deleted, `recover` makes a new one in any
  of the four zones, which downloads the newest checkpoint (88 GB) and the run's artifacts and
  resumes (`"event":"resumed"`). Up to 45 minutes of training since the last checkpoint and
  about 15 to 30 minutes of start-up are lost each time. In a reading, the done shards are kept
  and only the rest run.

**Stop and ask Kevin** if:
- `recover` exits before the run is done, or the cap stops the run (then step 10);
- no new trainer progress line for 75 minutes in training, no new reading line for 45 minutes in
  a reading, or no new job line for 45 minutes at any other time;
- a crash, an error, "refused" or a WARNING appears. The job refuses (exit 2) if a Mark 3 file
  or A0's rows aren't there or aren't theirs, if the engine or the Python files aren't the launch
  commit's, if the k200 tables aren't theirs, or if the config isn't the planned one. One case
  needs Kevin's decision: "the engine source ... is not on this machine, and no earlier start of
  this run checked it" means a preemption came in the first minutes, after the machine's build
  but before the job had kept its own builds, and a new machine can't build (it has no engine
  source): the run can't go on, and a relaunch is Kevin's;
- the trainer crashes (`crashes` above 0 on `watch`): tools/cloud restarts it from its last
  checkpoint up to 3 times; tell Kevin at once and let it;
- a shard fails twice (a second "attempt 2 exited" line for the same shard), or more than three
  "attempt 1 exited" lines in one reading;
- an upload of a checkpoint or a stage file fails three times in a row ("upload of ... failed");
- the machine's memory passes 470 GB.

**9. Route L: on finish** (`recover-route-l.log` ends with "finished: the run is done", and
`recover` has exited). First the stage files in the bucket (names not printed):
```
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env) && gcloud storage ls -l "gs://$B/runs/s1b-bp2-route-l/artifacts/route-l-*.bps" | awk '/route-l-[0-9]+\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env) && gcloud storage du -s "gs://$B/runs/s1b-bp2-route-l/"
```
The first lists one file per stage reached (1,024M, then each stage to the stop), each about
14,660,000,000 bytes (all within a few bytes of each other). The second gives what the run
leaves in the bucket (the stage files and the two last checkpoints): write it down. Then:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env artifacts --only 's1b-bp2-*' | head -1
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env artifacts --download ~/s1b-bp2/route-l --only 's1b-bp2-*'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env artifacts --download ~/s1b-bp2/route-l --only 'stages.jsonl'
cd ~/pokerscribe && python3 -c 'import json, os; d = os.path.expanduser("~/s1b-bp2/route-l/"); s = json.load(open(d + "s1b-bp2-summary.json")); print(s["complete"], s["kind"], s["phase"], sorted(s["stages"]), s["br6"] is not None)'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-bp2/a0/s1b-bp2-* ~/s1b-bp2/route-l/s1b-bp2-* ~/s1b-bp2/route-l/stages.jsonl > ~/s1b-bp2/sha256.txt && wc -l ~/s1b-bp2/sha256.txt
```
The first gives the count and size of what the download fetches (a few thousand files a reading
and tens of MB; if it says GB, stop and ask Kevin). The fourth prints `True route-l launch`, the
stages read and whether BR6 ran (`False` only after a calibration stop or a stop at 4,096M). The
fifth gives Route L's final cost line. The machine deleted itself; `cleanup` keeps the bucket.
The leftovers must list no machine of this run.

**10. If a cap or the calibration stopped a run.** Don't relaunch or resume. The calibration stop
is a planned end (`s1b-bp2-summary.json` has the calibration's figures): steps 9 and 11 as
written. A cap stop ends with no `"event":"done"` and `"complete": false`: what the run read so
far is what it measured, and the manager reads it. The time limit deletes the machine and its
disk; check `leftovers` as in step 9.

**11. Report.** Write `~/s1b-bp2/report.md` with, for each run:
- from `s1b-bp2-summary.json`: `complete`, `kind`, `phase`, `machine`, the stages and their files
  (`stages`: file, bytes, sha256), and for Route L `calibration` (the speed, the resident memory,
  the checkpoint's seconds and `passes`);
- the decision lines with their times (Route L), and the time each phase started;
- from each run's `s1b-bp2-files.json`: the Mark 3 files' sizes and sha256s. R+'s must be
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, and the 4,096M file's must
  be the same in A0 and Route L (say so first, in bold, if not);
- the stage files' upload lines (bytes and seconds) and the first checkpoints' upload seconds;
- the bucket's size for Route L after the run (step 9) and its cost a month at about $0.02 a GB;
  the checkpoints stay until Kevin decides (not deleted by this session);
- `~/s1b-bp2/sha256.txt` (every downloaded file's sha256);
- each run's final cost line, against Kevin's caps ($4.80; Route L's);
- the leftovers after each run, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, new machines, restarts, retried shards,
  warnings, what Kevin decided);
- each run's launch and end times, and `git rev-parse --short HEAD`.

Don't read the readings' figures or add them up: the manager's session reports them from the
folder. Check the file for any project, bucket or account name, then tell Kevin it is ready to
send to the manager session with the folder zipped (`cd ~ && zip -q -r s1b-bp2.zip s1b-bp2`).
Say that A0 says whether Mark 3's longer-trained files beat R+, and Route L trains and reads a
new base by the plan's rules; neither promotes anything (S1b's gate judges the searcher built on
the result). The final reading and the leaf build are the next run, with their own brief and
cap ($30).
