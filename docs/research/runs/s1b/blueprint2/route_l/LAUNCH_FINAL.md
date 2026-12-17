# S1b Route L: launch brief for the final run (the final reading, then the leaf tables)

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`, as Route L's was
(`LAUNCH.md` in this folder). Kevin pastes everything below the line as one message once all of
these hold:
- the PR that adds this file has merged into main (step 1 checks it);
- Route L has finished: its `s1b-bp2-summary.json` says `True route-l launch`, its machine is
  gone, and its records are in `~/s1b-bp2/route-l/` on this Mac (`LAUNCH.md`, step 10). If Route
  L stopped at M4 (4,096M), there is no final run (`../PLAN.md` section 4): this brief is not
  used;
- a fresh independent review of the job (`tools/s1b_bp2/final.py`), its configs, the dry run
  (`dry_run_final/README.md`) and this brief has been answered (`../PLAN.md` section 9,
  safeguard 4: the run leads to more than $10). **Not done yet**: its answers go in a section
  here, "The independent review", as in `LAUNCH.md`;
- Kevin has answered step 0.

Kevin's decision (15 Dec 2026, `docs/research/MANAGER.md`): this run, the final reading and the
leaf tables, is **capped at $30**. The dry run measured the build at about 16.4 hours, not the
plan's 11.4 (below, "Cost"): at today's prices the $30 cap buys 19.0 hours and the central
estimate is 19.1, so step 0 asks Kevin first. Every command is one copy-paste Terminal line
starting with `cd ~/pokerscribe && `, so each works on its own in a new Terminal window, and
each check says what it must print: Kevin can also run the steps himself, in order.

The plan is `../PLAN.md` (sections 4, 7 and 9); the job is `tools/s1b_bp2/final.py` (its
docstring has every step), which runs `tools/s1b_bp2/job.py`'s reading with the frozen reader
`tools/s1b_bp2/read.py` and then the leaf build; the dry run is `dry_run_final/README.md`. Where
they differ from this brief, the brief wins (it never raises a cap).

## Cost (measured in the dry run, 17 Dec 2026)

The leaf build costs more a turn start on Route L's tree than on Mark 3's: 26.3 nodes under each
two-player turn start against 18.3 (`search leaf`'s own count, 1.437 times), and 1.431 times
the CPU a turn start in the dry run (20,000 deals on both trees with the same threads, at 10
buckets; `dry_run_final/README.md`, section 3). The plan scaled
the judged build (4.35 hours for Mark 3's 45,999 turn starts) by the turn starts alone (11.4
hours for 120,922). With the per-start cost as well:

| Phase | Hours | Source |
| --- | ---: | --- |
| Boot, the Rust build of `blueprint`, the k200 tables, F (14.66 GB) and R+ (5.88 GB) put on the disk | 0.4 | A0's and Route L's launches |
| The job's builds (bindings, lbr6, search) | 0.15 | A0's |
| The final reading, 1,630 shards (A0 read 2,460 in about an hour) | 1.0 | `../PLAN.md` section 4 |
| The leaf build, 473 parts of 256 turn starts | 16.4 | the judged build's CPU a turn start, times 1.431, on 64 cores at its use (0.89) |
| The table's sha256 (310 GB) | 0.1 | the disk's 1,000 MB/s |
| The table's upload (309.6 GB) | 1.1 | the judged build's 117.8 GB in 1,564 s (75 MB/s) |
| **In all** | **19.1** | |

At $1.579 an hour (c4a-highcpu-64 Spot $1.445888, the IP and the 700 GB disk) that is **about
$30.2 central**; the cap buys 19.0 hours. If F does not pass, the run ends after the reading:
about 1.6 hours, $2.5. The parts go up during the build (5 MB/s on average), so a preemption
loses only the part being built plus the next machine's boot and its download of the parts done
(up to 310 GB inside the region, roughly 20 to 70 minutes). Not measured here: the per-start
ratio at 200 buckets (the walk is the same tree, so it should hold; a larger file may make it a
little worse), and the upload speed of a 310 GB object.

**What a $30 cap does in the central case**: the build ends at about 18.0 hours, its record
(size, sha256, header) and all 473 parts are in the bucket by then, and the cap ends the run
during the table's upload, about 7 minutes before its end (the job itself has ended by then,
so the supervisor's 15 minutes of margin don't apply: the upload goes on to the time limit). The table is then in the bucket as
its parts: `search leaf` on the same F with the parts in its work folder builds nothing and only
assembles the table (minutes, on the machine that uses it), byte for byte the recorded one if
it is given F by the same file name (`--strategy route-l-<iterations>.bps`, run from the folder
holding F: the header names the path). A slow build or a preemption ends it earlier, during the
build: the parts done are in the bucket, and a relaunch (Kevin's) goes on from them.

## The independent review

Pending (`../PLAN.md` section 9, safeguard 4). The launch waits for it.

---

You are launching and watching one cloud run, Route L's final run, capped by Kevin, then
reporting it. It takes **F**, Route L's result (its stage file `route-l-<iterations>.bps`, 14.66
GB, in the bucket), and plays it against **R+** (Mark 3's `strategy-1024000000.bps`, 5.9 GB) at
the seven practice tables twice on fresh decks, with two exploiter programs and an arena: the
final reading. The job's frozen reader decides whether F becomes S1b's base candidate. Only if
it does, the job builds **S's leaf tables** on F (`search leaf`, 16M deals at each of 120,922
two-player turn starts: a 310 GB table), linking each finished part (473 of them, 655 MB each)
into the run's folder so that tools/cloud uploads it, and keeps the table. The programs play only
each other: nothing talks to any poker site. Read only what a step below needs from
`docs/research/runs/s1b/blueprint2/PLAN.md`.

| | The final run |
| --- | --- |
| Where | c4a-highcpu-64 (64 vCPUs, 128 GB), Spot, 700 GB disk |
| Settings | `~/.config/pokerscribe/cloud-s1b-bp2-final.env` (example: `docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-final.env.example`) |
| Config | by Route L's result (step 2): `final-l4096.json`, `final-l8192.json`, `final-l16384.json` or `final-l32768.json` |
| Files | F from the bucket's `s1b-bp2-route-l` (and Route L's records: its readings and stage records); R+ from `six-lean-1` |
| Run (bucket folder) | `s1b-bp2-final` (machine `ps-s1b-bp2-final`) |
| Folder on the Mac | `~/s1b-bp2/final/` |
| Cost | cap **$30** (or Kevin's answer in step 0); $1.579 an hour at the example's Spot price; central about $30.2 if F passes, $2.5 if not |
| Time | about 1.6 hours if F does not pass; about 19.1 hours if it does |
| Shards | 1,630 (the tables 1,400, the exploiters 200, the arena 30) |
| At the end | the machine and its disk are deleted (also at a preemption and at the time limit); the parts and the table stay in the bucket |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is Kevin's. Never raise `BUDGET_USD` beyond the figure Kevin gives in step 0. Never
  `resume` or relaunch after a cap or a rule stops the run.
- **Never download a strategy file, a leaf part or a table** (`route-l-*.bps`,
  `strategy-*.bps`, `bp2-leafpart-*`, `bp2-kept-*`, `*.leaf`: 14.7 GB, 5.9 GB, 310 GB and 310 GB
  of internet egress). Every download below names `s1b-bp2-*` only.
- Never delete anything in the bucket: the parts and the table are this run's purpose (S1b's
  launch reuses them), Route L's files and checkpoints stay until Kevin decides. Never delete or
  move anything in `~/phase8`, `~/abstraction`, `~/mark3` or `~/s1b-bp2/route-l`.
- The run starts only after Route L has finished and its machine is gone (step 2): both need 64
  of the global quota's 72 vCPUs.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`s1b-bp2-route-l` and `six-lean-1` are only read).
- The reading is the job's, by the frozen reader, once. Don't read or add up its figures: the
  manager's session reports them. Write down its decision line (`"result"`: `F` or `null`) and
  its time.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**0. Kevin's decision.** Ask Kevin, and write the answer down: "The dry run measured the leaf
build at about 16.4 hours, not the plan's 11.4 (Route L's tree has 1.44 times Mark 3's nodes a
turn start). The run's central cost is about $30.2 against the $30 cap, which buys 19.0 hours.
Keep $30 (in the central case the cap ends the run during the table's upload, with every part
and the table's record in the bucket; a slow build ends earlier), or set a new cap (about $37.75
covers the slow case, 1.25 times the central, as the judged build's cap was)?" His figure goes
in `BUDGET_USD` in step 3 (`30` if he keeps it). Without an answer, the run waits.

**1. Pull.** The job refuses (exit 2) unless the engine folder and the Python files it runs are
exactly the ones its config names, so check every config here first.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_bp2/final.py tools/s1b_bp2/job.py tools/s1b_bp2/read.py docs/research/runs/s1b/blueprint2/route_l/
cd ~/pokerscribe && python3 -m tools.s1b_bp2.final --sources engine | python3 -c 'import json, sys; m = json.load(sys.stdin); d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, "engine", m["engine"]["digest"] == c["engine"]["digest"], "python", m["python"] == c["python"]) for f in ("final-l4096.json", "final-l8192.json", "final-l16384.json", "final-l32768.json") for c in [json.load(open(d + f))["sources"]]]'
cd ~/pokerscribe && python3 -c 'import json; d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, c["route_l"]["agent"], c["files"]["F"]["file"], c["files"]["F"]["bytes"], c["files"]["R"]["file"], c["files"]["R"]["sha256"][:12], c["leaf"]["deals"], c["leaf"]["seed"], c["leaf"]["turn_starts"], c["leaf"]["disk_gb"], c["route_l"]["run"]) for f in ("final-l4096.json", "final-l8192.json", "final-l16384.json", "final-l32768.json") for c in [json.load(open(d + f))]]'
cd ~/pokerscribe && shasum -a 256 tools/s1b_bp2/read.py
```
The first must print nothing after the pull; the second the three files, and the folder with
the four `final-l*.json` configs, `cloud-s1b-bp2-final.env.example`, `LAUNCH_FINAL.md` and
`dry_run_final`; the third `engine True python True` for each of the four configs; the fourth
```
final-l4096.json L4096 route-l-4096000000.bps None strategy-1024000000.bps 0b20bc0bfff9 16000000 1302957 120922 640 s1b-bp2-route-l
final-l8192.json L8192 route-l-8192000000.bps None strategy-1024000000.bps 0b20bc0bfff9 16000000 1302957 120922 640 s1b-bp2-route-l
final-l16384.json L16384 route-l-16384000000.bps None strategy-1024000000.bps 0b20bc0bfff9 16000000 1302957 120922 640 s1b-bp2-route-l
final-l32768.json L32768 route-l-32768000000.bps None strategy-1024000000.bps 0b20bc0bfff9 16000000 1302957 120922 640 s1b-bp2-route-l
```
(F's size is `None` in every config: the job takes it, and its sha256, from Route L's stage
record); the fifth the frozen reader,
`41387150a60154f03e7ebf36a2dc6a70df269106355c097bb86f2b3ee5e0724f  tools/s1b_bp2/read.py`.
Otherwise stop and ask Kevin (the PR isn't on main yet, main has changed the engine or these
Python files since the configs were written, or the checkout has extra files under `engine/`,
`app/` or `tools/`).

**2. Route L's result and the config.** Seconds. From Route L's records on this Mac
(`LAUNCH.md` step 10 downloaded them), the job prints Route L's stop, F and the config to
launch:
```
cd ~/pokerscribe && python3 -m tools.s1b_bp2.final --which ~/s1b-bp2/route-l | tee ~/s1b-bp2/final-which.json
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env leftovers
```
The first must end with `"problems": []` and give `"config"` (one of the four), `"f"` (F's
stage, iterations, file, size and sha256) and `"stop"` (the stage, the rule, `doubling` or
`last`, and the result, the config's agent). Write them down. Exit 2 with problems listed (an
M4 stop, two stops, a reading after the stop, a missing stage record): stop and ask Kevin. The
second must list no machine of Route L (`ps-s1b-bp2-route-l`): if it does, stop and ask Kevin.

**3. Settings, files and the launch's dry run.** Minutes. Every `tools.cloud` command below
writes the `--settings` flag out in full.
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Route L and Mark 3 are) with a small script that never
  prints the values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-final.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-final.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
- Route L's result sets the config and F's file (step 2's `"config"`):
  ```
  cd ~/pokerscribe && python3 - ~/.config/pokerscribe/cloud-s1b-bp2-final.env ~/s1b-bp2/final-which.json <<'EOF'
  import json, sys
  f, w = sys.argv[1:]
  cfg = json.load(open(w))["config"]
  fname = json.load(open(cfg))["files"]["F"]["file"]
  out = []
  for line in open(f):
      k, _, v = line.rstrip("\n").partition("=")
      if k == "TRAINER_CONFIG":
          line = f"TRAINER_CONFIG={cfg}\n"
      elif k == "REUSE_ARTIFACTS":
          p = v.split(",")
          p[2] = "s1b-bp2-route-l:" + fname
          line = "REUSE_ARTIFACTS=" + ",".join(p) + "\n"
      out.append(line)
  open(f, "w").writelines(out)
  print("set", cfg, fname)
  EOF
  ```
  It prints `set docs/research/runs/s1b/blueprint2/route_l/final-l<N>.json route-l-<N>000000.bps`
  for step 2's result.
- `BUDGET_USD`: the example holds `30`; if Kevin gave another cap in step 0, write his figure
  there (nothing else).
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888, Google's of 27 Nov 2026; keep it if he has
  none).
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-final.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -E '^(BUDGET_USD|TRAINER_CONFIG)=' $F && sed -n 's/^REUSE_ARTIFACTS=//p' $F | tr ',' '\n'
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-final.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD|TRAINER_CONFIG|REUSE_ARTIFACTS)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-final.env.example) && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-final.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  The first must print `3`, the `BUDGET_USD` line (step 0's figure), step 2's config, then four
  lines: `s1b-bp2-route-l:s1b-bp2-stage-*.json`, `s1b-bp2-route-l:s1b-bp2-reading-*.json`,
  `s1b-bp2-route-l:route-l-<N>000000.bps` (step 2's F) and
  `six-lean-1:strategy-1024000000.bps`. The second `same`, the third three `same` lines.
  Anything else: stop and ask Kevin.
- The k200 tables (the launch uploads this folder; the job refuses other sizes or sha256s), and
  the files in the bucket (names not printed):
  ```
  cd ~/pokerscribe && ls -l ~/abstraction/k200
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-final.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-final/" 2>/dev/null | wc -l
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-final.env) && gcloud storage ls -l "gs://$B/runs/s1b-bp2-route-l/artifacts/route-l-*.bps" "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-final.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-route-l/artifacts/s1b-bp2-reading-s*.json" "gs://$B/runs/s1b-bp2-route-l/artifacts/s1b-bp2-stage-s*.json" | awk '{n = split($NF, p, "/"); print p[n]}'
  ```
  The first must list `flop.abs` at 1449675 bytes, `turn.abs` at 14289343 and `river.abs` at
  123332276 (other files there are uploaded too: write them down). The second must print `0`
  (this run's folder is empty: its first machine). The third must list Route L's stage files
  with F's at step 2's size, and `strategy-1024000000.bps 5881958696`. The fourth must list the
  same readings and stage records as `~/s1b-bp2/route-l/` has
  (`cd ~/pokerscribe && ls ~/s1b-bp2/route-l/ | grep -E 's1b-bp2-(reading|stage)-s[0-9]+\.json'`
  prints them). Anything else: stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env leftovers`:
  write down every machine listed and its type. This run's machine listed: stop and ask Kevin
  (it was launched already). Any machine of more than 8 vCPUs: stop and tell Kevin the run waits
  (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an image: stop
  and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env check`
  must end with "all checks passed", with the quota lines as in `LAUNCH.md` step 3:
  `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8 and "CPUS_ALL_REGIONS has room for
  64 vCPUs", and a C4A line with room for 64 vCPUs. Otherwise, or a FIX line on either: stop and
  tell Kevin the run waits. The machine-type line must show c4a-highcpu-64 with 128 GB.
- The service account's right to delete the machine (without it a finished machine powers off
  and its 700 GB disk bills about $0.13 an hour, $95 a month, until `cleanup`):
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-final.env && P=$(sed -n 's/^PROJECT=//p' $F) && S=$(sed -n 's/^SERVICE_ACCOUNT=//p' $F) && { [ -n "$S" ] || S="$(gcloud projects describe "$P" --format='value(projectNumber)')-compute@developer.gserviceaccount.com"; } && gcloud projects get-iam-policy "$P" --flatten=bindings --filter="bindings.members:serviceAccount:$S" --format='value(bindings.role)' | grep -xE 'roles/(owner|editor|compute\.admin|compute\.instanceAdmin(\.v1)?)' || echo "NO DELETE ROLE"
  ```
  It must print a role. `NO DELETE ROLE`: tell Kevin; the launch can still go ahead, and step 6's
  `leftovers` then finds the powered-off machine, which `cleanup --yes` deletes.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env launch --dry-run`
  must show "bundle ... config/final-l<N>.json ..." (step 2's config); a machine
  `c4a-highcpu-64`, `SPOT`, with `--instance-termination-action=DELETE`,
  `boot-disk-size=700GB`, `hyperdisk-balanced`, `--boot-disk-auto-delete`,
  `--scopes=storage-rw,compute-rw`, `provisioned-iops=4000` and `provisioned-throughput=1000`;
  "price $1.5791/h (machine $1.4459, IP $0.0025, disk $0.1307)" (a little different with today's
  Spot price); and with $30 "cap $30.00 buys about 19.0 h" with "GCE deletes it after
  18h59m54s of running" (about that; with Kevin's other cap, that cap over the price). If the
  cap buys less than 2 hours, or less than 19.1 hours when Kevin chose a new cap to cover the
  build: stop and ask Kevin. Otherwise stop and ask Kevin if anything else differs.

**4. Launch.** Tell Kevin first: "Route L's final run: F (Route L's <result>) against R+ at the
seven tables twice, with the two exploiters and the arena, about an hour after boot; if F
passes, S's leaf tables on F, about 16.4 hours more and the table's upload. About $30.2 in all
at $1.58 an hour if F passes, $2.5 if not; capped at $<cap>."
```
cd ~/pokerscribe && mkdir -p ~/s1b-bp2 && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env launch
```
Then ask Kevin to run in a second Terminal window, the Mac on power and awake for the next day:
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env recover 2>&1 | tee -a ~/s1b-bp2/recover-final.log
```
If the Mac sleeps or `recover` stops, a preempted machine is deleted and nothing bills; the run
waits until `recover` runs again (the same command).

**5. Watch** every 15 minutes during the reading, every 30 during the build:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env logs -n 5
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env logs --supervisor -n 5
cd ~/pokerscribe && tail -5 ~/s1b-bp2/recover-final.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 10 to 30 minutes: boot, the Rust build of `blueprint`, the k200 tables, the wheel,
  then `reusing` F (about 14.66 GB), R+ (5.88 GB) and Route L's readings and stage records (small)
  in the logs;
- then the job's lines: `{"event":"started",...,"kind":"readings","phase":"launch"}`;
  `{"event":"step","file":"route-l-<N>000000.bps","result":"L<N>","rule":"<rule>","state":"done","step":"route-l","stop":"s<N>"}`
  (step 2's stop); `"step":"sources"` done (it reads F and R+ for their sha256s: a few
  minutes); the `bindings`, `lbr6` and `search` builds running and done (a few minutes each);
  then `{"cores":64,"event":"step","shards":1630,"step":"reading-r"}`;
- then `{"event":"reading","shards":1630,"shards_done":N}` rising: the arena (30), the
  exploiters (200) and the tables (1,400);
- **the decision**: `{"decision":null,...,"state":"read","step":"reading-r"}`, then either
  - F is not the candidate: `{"event":"done","outcome":{"end":"read",...,"result":null,"rule":"final",...}}`,
    `run done: the trainer finished` and `deleting this machine and its disk: run done` (about
    1.6 hours from the launch); or
  - F is the candidate (`"result":"F"` in the run's later end line): the leaf build,
    `{"event":"step","parts_linked_back":0,"parts_on_disk":0,"resuming":false,"state":"running","step":"leaf"}`,
    then `{"event":"leaf","iterations":0,"parts":473,"parts_done":0,"target_iterations":7568000000,"turn_starts":120922}`
    (**120,922** turn starts; any other count: the job stops the build and refuses), and
    `{"event":"leaf",...,"parts":473,"parts_done":N,...}` rising about one part every 2 minutes
    (16.4 hours for 473), each followed in the supervisor's log by
    `uploaded artifacts/bp2-leafpart-NNNNN.leafpart (655360xxx bytes, N s)`;
- at the build's end: `"step":"leaf-sha256"` running (minutes), `"step":"leaf-keep"` done
  (`bp2-kept-route-l-<N>000000.bps.leaf`), `"step":"leaf"` done with the table's bytes (about
  309,561,000,000), then
  `{"event":"done","outcome":{"end":"leaf",...,"result":"F","rule":"final",...}}`; in the
  supervisor's log the last parts, then `uploaded artifacts/bp2-kept-route-l-<N>000000.bps.leaf`
  (about 309.6 GB, about 70 minutes), `run done: the trainer finished` and `deleting this machine
  and its disk: run done`;
- memory on `watch`'s line under about 100 GB in the reading, about 20 GB in the build;
- cost rising about $1.58 an hour;
- a shard that fails once is run again ("attempt 1 exited with status ..."): write each down;
- a preemption is normal (at most 10): the machine is deleted, `recover` makes a new one (in any
  of the four zones), which takes the done shards and the finished parts back from the bucket
  (`restoring artifacts/bp2-leafpart-NNNNN.leafpart (655360xxx bytes) from the bucket` lines, up
  to 310 GB of parts: up to an hour) and F, R+ and Route L's records again (`reusing` lines),
  and goes on; in the build,
  the next `"step":"leaf"` line shows `"resuming":true` and `"parts_linked_back"` with the parts
  restored, and the build goes on from there.

**Stop and ask Kevin** if:
- `recover` exits before the run is done, or the cap stops the run (step 7);
- a crash, an error, "refused" or a WARNING appears (the job refuses, exit 2, if F or R+ isn't
  its size or sha256, Route L's records aren't the ones step 2 read, the engine or the Python
  files aren't the launch commit's, the k200 tables aren't theirs, the build's turn starts
  aren't 120,922, or there is less than 640 GB free before the build; it exits 1 if a build
  fails);
- a shard fails twice (a second "attempt 2 exited" line for the same shard): the job records
  it, goes on with the others and exits 2 at the end, naming it; no leaf build follows. Tell
  Kevin at once;
- the leaf build fails (`s1b-bp2 final: leaf: exited with status N, running it once more from
  its parts`): tell Kevin at once and let it go on; a second failure ends the run (exit 2,
  `"the build failed twice"`), and a relaunch is Kevin's;
- more than three "attempt 1 exited" lines (something systematic);
- no new job line for 45 minutes before `"step":"reading-r"`, no new reading line for 30 minutes
  after it, or no new leaf line for 30 minutes during the build;
- the machine's memory passes 115 GB, or "No space left on device" appears.

**6. On finish** (`recover-final.log` ends with "finished: the run is done", and `recover` has
exited). The counts and sizes in the bucket, then the results (names not printed):
```
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-final.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-final/artifacts/s1b-bp2-r-*.done.json" | wc -l; gcloud storage ls "gs://$B/runs/s1b-bp2-final/artifacts/bp2-leafpart-*" 2>/dev/null | wc -l; gcloud storage ls -l "gs://$B/runs/s1b-bp2-final/artifacts/bp2-kept-*" 2>/dev/null | awk '/\.leaf$/ {n = split($NF, p, "/"); print p[n], $1}'
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-final.env) && gcloud storage du -s "gs://$B/runs/s1b-bp2-final/"
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env artifacts --only 's1b-bp2-*' | head -1
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env artifacts --download ~/s1b-bp2/final --only 's1b-bp2-*'
cd ~/pokerscribe && python3 -c 'import json, os; d = os.path.expanduser("~/s1b-bp2/final/"); s = json.load(open(d + "s1b-bp2-summary.json")); f = json.load(open(d + "s1b-bp2-files.json")); l = s.get("leaf") or {}; print(s["complete"], s["kind"], s["phase"], s["route_l"]["stop"]["stage"], s["route_l"]["stop"]["result"]); [print(k, v["bytes"], v["sha256"][:12]) for k, v in sorted(f.items())]; print("leaf", l.get("state"), l.get("turn_starts"), l.get("bytes"), (l.get("sha256") or "")[:12], (l.get("kept") or {}).get("name"))'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-final.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-bp2/final/s1b-bp2-* > ~/s1b-bp2/final-sha256.txt && wc -l ~/s1b-bp2/final-sha256.txt
```
- The first prints `1630`, then, if F passed, `473` and the kept table with its size (the same
  bytes as the summary's `leaf` line below); if F did not pass, `0` and nothing.
- The second is the run's size in the bucket (about 620 GB if F passed; under 1 GB if not):
  write it down with its cost a month at about $0.02 a GB (about $12.4).
- The third gives the count and size of what the download fetches (about 4,900 files and tens
  of MB; if it says GB, stop and ask Kevin).
- The fifth must print `True readings launch` with Route L's stop and result (step 2's), then
  the two files with their sizes and the first 12 hex digits of their sha256s (F's as step 2's
  `"f"`, R+'s `0b20bc0bfff9`), then `leaf done 120922 <bytes> <sha256> bp2-kept-route-l-<N>000000.bps.leaf`
  if F passed, or `leaf None None None None None` if not. Anything else: stop and ask Kevin.
- The sixth gives the final cost line. The machine deleted itself; `cleanup` finds nothing to
  delete or deletes what is left, and keeps the bucket. The leftovers must list no machine of
  this run.

**7. If the cap stopped the run.** Don't relaunch or resume. A cap stop ends with no
`"event":"done"` line and `"complete": false` in the summary; do step 6 anyway (its counts say
how far it got). If `s1b-bp2-leaf.json` has `"state": "done"` and the bucket has all 473 parts
but no kept table, the cap came during the table's upload (above, "Cost"): the table is
complete in its parts and its record. If fewer parts are there, the build was cut short: the
parts done stay in the bucket for a relaunch, which is Kevin's. Either way tell Kevin what step
6 printed. The time limit deletes the machine and its disk; check `leftovers` as in step 6.

**8. Report.** Write `~/s1b-bp2/final-report.md` with:
- step 0's answer (the cap) and step 2's lines (Route L's stop, F, the config);
- from `s1b-bp2-summary.json`: `complete`, `kind`, `phase`, `machine`, `route_l` (the stop and
  F), and `leaf` (state, file, bytes, sha256, turn starts, seconds, CPU seconds, kept);
- from `s1b-bp2-files.json`: F's and R+'s sizes and sha256s. R+'s must be
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, and F's must be Route L's
  stage record's (say so first, in bold, if not);
- from `s1b-bp2-lbr6.json` and `s1b-bp2-search.json`: `cargo_version` (it must be the same Rust
  as Route L's `s1b-bp2-lbr6.json`: `cd ~/pokerscribe && grep -h cargo_version ~/s1b-bp2/route-l/s1b-bp2-lbr6.json ~/s1b-bp2/final/s1b-bp2-lbr6.json`;
  say so first, in bold, if not);
- the decision line with its time (the reading's figures are the manager's to report: don't
  read or add them up);
- if F passed, from `s1b-bp2-leaf.json`: every attempt's `seconds`, `cpu_seconds`,
  `peak_bytes`, `free_disk_bytes`, `resumed`, `parts_linked_back` and its `watch` record
  (`disk_peak_bytes`, `fs_used_peak_bytes`, `fs_free_least_bytes`, `peak_part_resident_bytes`):
  these are the build's disk and memory at full scale, against the dry run's estimates (a peak of
  619.5 GB, about 18.5 GB resident);
- the supervisor's upload lines for the first few parts and for the kept table (bytes and
  seconds);
- the bucket's size for the run (step 6) and its cost a month; the parts and the table stay
  until Kevin decides (not deleted by this session);
- `~/s1b-bp2/final-sha256.txt`;
- the final cost line against the cap;
- the leftovers after the run, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, new machines, restarts, retried shards, the
  build's failures, warnings, what Kevin decided);
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session with the folder zipped:
```
cd ~ && zip -q -r s1b-bp2-final.zip s1b-bp2/final s1b-bp2/final-report.md s1b-bp2/final-which.json s1b-bp2/final-sha256.txt
```
Say that the final reading decides whether Route L's result becomes S1b's base candidate, and
that this promotes nothing: S1b's gate judges the searcher built on it. If F passed, S's leaf
tables on F are in the bucket (`bp2-kept-<F>.leaf`, and its 473 parts), for S1b's launch, which
is priced and briefed in its own plan.
