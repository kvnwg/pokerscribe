# S1b Route L: launch brief (A0, then Route L)

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`, as the judged run's
was (`../../r0_search/LAUNCH_JUDGED.md`). Kevin pastes everything below the line as one message
once all of these hold:
- the PR that adds this file has merged into main (step 1 checks it);
- the free check has read clean (`../PLAN.md` section 8; its entry in
  `docs/research/experiments.md`): done on 16 Dec 2026, under `free_check/plan.json`'s amendment
  5 (Kevin's decision (c1): item (v) again with the searcher's `multi=off`, on fresh seeds),
  `passes` true, no stop (`free_check/results/readings/summary.json`);
- the independent review of the plan, the job and reader, and the leaf build's path on a merged
  tree has been answered (`../PLAN.md` section 9, safeguard 4; below, "The independent review").

Kevin's decisions (15 Dec 2026, `docs/research/MANAGER.md`, "Latest"): **Route L approved**,
`six-lean` with merged limps at k200, **capped at $180** for training (the plan's stop rules
apply; the final reading and the leaf tables are the next run, capped at $30). **A0 runs on a
cloud machine.** It was to run on Kevin's Mac, but on 15 Dec the Mac had about 1 GB of free disk
and only Mark 3's 1,024M file, and A0 there needs about 16 GB (the 2,048M and 4,096M files, 5.9
GB each, are in the bucket only; the Rust builds take about 3 GB more). So A0 takes decision 3's
default: a c4a-highcpu-64, about 1.5 hours, about $2.3, capped at **$4.80**, a small run (at most
$5 and 3 hours) and so pre-authorized; no strategy file is downloaded. If Kevin frees the room
and wants A0 on the Mac instead, the appendix has it (no machine, about 8 hours, about $1.41 of
egress). Every command is one copy-paste Terminal line starting with `cd ~/pokerscribe && `, so
each works on its own in a new Terminal window, and each check says what it must print: Kevin
can also run the steps himself, in order.

The plan is `../PLAN.md` (sections 4, 6, 7, 9 and 11); the job is `tools/s1b_bp2/job.py` (its
docstring has every step) and its reader `tools/s1b_bp2/read.py`; the dry run is
`dry_run/README.md` (`dry_run/a0_local.py` for the appendix's path on the Mac). Where they
differ from this brief, the brief wins (it never raises a cap).

## The independent review (15 Dec 2026), answered

A fresh session reviewed the plan, the job, the reader, the configs and this brief at 153863b
(`route_l/REVIEW.md` on the branch `claude/s1b-route-l-review`). Blocking: none in the code.
Each item, fixed (with its commit) or accepted (with the reason):

| Item | Answer |
| --- | --- |
| S1, the reader ignores illegal actions | Fixed (241f3fc): each lbr6 condition's `illegal_lbr6` and `illegal_opponents` and the arena's `illegal_actions` are summed per condition and in every reading; any count above 0 is a `ReadError` and the job exits 2. Tests with a fake lbr6 and a fake arena that report one. The five configs written again after every fix (last at f2f6bde); step 1's reader sha256 is the final one (`41387150...`). |
| S2, the dry run older than the pinned sources | Fixed: both dry runs again on the launch's tools (beee086: after main's #265, every fix here and Kevin's x4 > 0). `rehearse.py` passed every step in 1,926 s (A0, three Route L machines with two SIGTERMs, every stage read through the last, M4 with its five conditions on the real engine, BR6, the calibration stop). `a0_local.py` passed on its second try: the first stopped at its last check in the script itself, which unpacked the reader's `lbr6_rows` as before S1; the script now also checks the illegal-action counts (0), the job and the reader unchanged. `dry_run/README.md`. |
| S3, M4 continues at x4 = 0 | Kevin's decision (15 Dec 2026): M4 gets a fourth condition, x4 > 0 (the point estimate of merged limps minus Mark 3 at matched 4,096M iterations above zero), with A1 the alternative when it fails (`../PLAN.md` section 7). Done in f2f6bde: `make_config.py`'s `X4_GAIN` is `{"z": 0.0, "above": 0.0}`, so every config's `rules.x4_gain` holds it; the reader reads it, with tests on both sides of zero; step 1 prints it. A1 needs Mark 3's 4,096M checkpoint, which is still not verified (step 2). |
| S4, A0's memory gate | Fixed (241f3fc): priors 0.8 GB (tables, arena) and 1.0 GB (exploiters), above the measured private peaks, so all 64 shards run at once; step 5 says so. |
| S5, two builds of lbr6 in M4 | Fixed (0a67fa0): both settings examples pin `RUST_TOOLCHAIN=1.97.0` (the dry run's), and step 12 compares the two runs' `cargo_version` lines. |
| S6, the $30 run not built | Fixed as far as $0 allows (0a67fa0; the count in `../PLAN.md` section 9): this review covered that run's reading config and the leaf walk only; its job gets its own dry run and a fresh review before launch, which sizes the disk from the build's measured peak (`../PLAN.md` section 9; step 12). The starts are counted with the fixed leaf walk: the free check's readings dry run wrote 120,922 on Vlm's merged stage, Route L's betting tree. |
| S7, the plan's rule for a failed reading | Fixed (0a67fa0): `../PLAN.md` section 7 now says what the job does. |
| M1, a stage record reused without its sha256 | Fixed (241f3fc): for a stage not yet read, the file is hashed again and the record written anew if they differ. Test. |
| M2, the calibration's speed about 3% low | Fixed (5349eb8): a session under a twentieth of the largest is left out of the speed (the trainer's first, 1M iterations ended by a checkpoint). Test. |
| M3, a preemption in the first minutes | Fixed (5349eb8): `tools/cloud/vm/startup.sh` gives a Python trainer's next machine the engine source and the pinned Rust even when it downloads the run's build, so the job can build again. Only that path changes; a plain trainer (the free check's cloud training) runs the same commands as before. Test in `tools/cloud/tests/test_startup.py`; step 9 updated. |
| M4, the self-delete's permission | Fixed (0a67fa0): steps 3 and 7 check the service account's role, as the free check's cloud launch does. |
| M5, the per-dollar costs at the central speed | The review's second option: accepted and stated in `../PLAN.md` section 7 (the bars stay the pre-registered dollars; at the calibration's floor a doubling costs up to 1.71 times as much). Kevin's to change, with S3. |
| M6, De against R+ not read after M4 | Fixed (241f3fc): each doubling reports De(s) against R+ on M4's rows, never a rule. Test. |
| M7, M4's waived form not in the plan | Fixed (0a67fa0): `../PLAN.md` section 7 and step 0. |
| M8, BR6's budgets are Mark 3's | Fixed (0a67fa0): said beside the figure in `../PLAN.md` section 7. |
| M9, storage after the run | Fixed (5349eb8): `MANAGER.md`, "Latest": about 250 to 265 GB, about $5 a month, outside the caps; the checkpoints decided 30 days after Route L ends. Step 12 reports the bucket's size and monthly cost. |
| M10, the free check's searcher is pre-#264 | Fixed (0a67fa0): `free_check/README.md` says (v) checks search through merged lines, not S1b's leaf values. |
| M11, MANAGER.md records A0 on the Mac | Fixed (5349eb8): `MANAGER.md`, "Latest": A0 on a c4a-highcpu-64, cap $4.80, and the approved caps beside the spend. |

---

You are launching and watching two cloud runs, A0 and then Route L, each capped by Kevin, then
reporting both. **A0** takes Mark 3's three strategy files (`strategy-1024000000.bps`, the base R+;
`strategy-2048000000.bps`; `strategy-4096000000.bps`; 5.9 GB each, all in the bucket) and plays
them against each other at seven practice tables, with two exploiter programs and an arena; it
trains nothing. Its results stay in the bucket, where Route L reads its exploiter rows against R+.
**Route L**, on a 64-core machine with 512 GB, trains a new six-player blueprint from scratch
(`six-lean` with merged limps), pauses at each stage file to play it against R+ the same way (at
4,096M also against Mark 3's 4,096M file, reusing A0's exploiter rows against R+), and goes on or
stops by the plan's pre-registered rules, then runs BR6 on the result. The programs play only each
other: nothing talks to any poker site. Read only what a step below needs from
`docs/research/runs/s1b/blueprint2/PLAN.md`.

| | A0 | Route L |
| --- | --- | --- |
| Where | c4a-highcpu-64 (64 vCPUs, 128 GB), Spot, 100 GB disk | c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 500 GB disk |
| Settings | `~/.config/pokerscribe/cloud-s1b-bp2-a0.env` (example: `docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-a0.env.example`) | `~/.config/pokerscribe/cloud-s1b-bp2-route-l.env` (example: `docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-route-l.env.example`) |
| Config | `a0.json` | by Kevin's decisions (step 0): `route-l.json` |
| Mark 3's files | the bucket's `six-lean-1`: all three | the bucket's `six-lean-1`: `strategy-1024000000.bps`, `strategy-4096000000.bps` |
| Run (bucket folder) | `s1b-bp2-a0` (machine `ps-s1b-bp2-a0`) | `s1b-bp2-route-l` (machine `ps-s1b-bp2-route-l`); reuses `s1b-bp2-a0`'s `s1b-bp2-r-fr-*` and `s1b-bp2-r-wr-*` |
| Folders on the Mac | `~/s1b-bp2/a0/` (its results, downloaded in step 6) | `~/s1b-bp2/route-l/` |
| Cost | cap **$4.80**; $1.51 an hour at the example's Spot price, about $2.3 | cap **$180**; $2.362 an hour at the example's Spot price; stop at 16,384M about 25 hours, about $58 (8,192M about $35; slow to 32,768M about 64 hours, $150) |
| Time | about 1.5 hours | 15 to 64 hours |
| Shards | 2,460 | 700 at 2,048M, 2,200 at 4,096M, 800 at each later stage |
| At the end | the machine and its disk are deleted (also at a preemption and at the time limit) | the machine and its disk are deleted (also at a preemption and at the time limit) |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The caps are Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after a cap or a
  rule stops a run.
- **Never download a strategy file or a checkpoint** (`route-l-*.bps`, `strategy-*.bps`,
  `*.ckpt`: 14.7 GB, 5.9 GB and 88 GB of internet egress, onto a Mac with little room). Every
  download below names `s1b-bp2-*` or `stages.jsonl` only.
- Never delete anything in the bucket: Route L's stage files are the next run's input (the final
  reading and the leaf build, a separate brief), and its checkpoints stay until Kevin decides.
  Never delete or move anything in `~/phase8`, `~/abstraction` or `~/mark3`.
- Route L starts only after A0 has finished, its machine is gone and its rows against R+ are in
  the bucket (step 6): Route L's job checks the rows before it trains, and refuses without them.
  The two machines never run at once (64 vCPUs each, a global quota of 72).
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket
  (`six-lean-1` is only read; `s1b-bp2-a0` is A0's, and Route L only reads it).
- The readings are the job's, by the frozen reader, once. Don't read or add up their figures:
  the manager's session reports them. Write down each reading's decision line (`continue` or
  `stop`) and its time.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**0. Kevin's decisions.** Route L's cap is approved: **$180** (15 Dec 2026); A0's is **$4.80**, a
small run (pre-authorized: at most $5 and 3 hours). Ask Kevin one thing and write the answer down:
the per-dollar part of the curve rule, decision 4 of `../PLAN.md` section 5 (kept, the plan's
default, or waived). It picks Route L's config:

| Cap | Per-dollar part | `TRAINER_CONFIG` (in `docs/research/runs/s1b/blueprint2/route_l/`) | `BUDGET_USD` |
| --- | --- | --- | --- |
| $180 | kept | `route-l.json` | `180` |
| $180 | waived | `route-l-waived.json` | `180` |

(`route-l-to16384.json` and `route-l-to16384-waived.json` are the $100 cap's, with the last stage
at 16,384M; use them only if Kevin lowers the cap to $100.) Waived, the per-dollar part goes from
M4 as well as from the doublings: M4's per-dollar condition reads g0 > 0 instead of 0.53 g0 >= 0.025
x $13.0, as each doubling's reads g > 0 (`../PLAN.md` section 7). Either way M4 also needs x4 > 0
(Kevin, 15 Dec 2026, on the review's S3); when it fails, the plan's alternative is A1, which needs
Mark 3's 4,096M checkpoint, not verified yet (step 2).

**1. Pull.** The job refuses (exit 2) unless the engine folder and the Python files it runs are
exactly the ones its config names, so check every config here first.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls tools/s1b_bp2/job.py tools/s1b_bp2/read.py docs/research/runs/s1b/blueprint2/route_l/
cd ~/pokerscribe && python3 -m tools.s1b_bp2.job --sources engine | python3 -c 'import json, sys; m = json.load(sys.stdin); d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, "engine", m["engine"]["digest"] == c["engine"]["digest"], "python", m["python"] == c["python"]) for f in ("a0.json", "route-l.json", "route-l-waived.json", "route-l-to16384.json", "route-l-to16384-waived.json") for c in [json.load(open(d + f))["sources"]]]'
cd ~/pokerscribe && python3 -c 'import json; d = "docs/research/runs/s1b/blueprint2/route_l/"; [print(f, [s["label"] for s in c["stages"]], c["rules"]["per_dollar_waived"], c["training"]["trainer"]["spec"]["limp"], c["training"]["trainer"]["spec"]["training"]["seed"], c["rules"]["x4_gain"]) for f in ("route-l.json", "route-l-waived.json", "route-l-to16384.json", "route-l-to16384-waived.json") for c in [json.load(open(d + f))]]'
cd ~/pokerscribe && shasum -a 256 tools/s1b_bp2/read.py
```
The first must print nothing after the pull; the second the two files, and the folder with
`a0.json`, the four Route L configs, the two examples, `LAUNCH.md`, `dry_run` and `free_check`;
the third `engine True python True` for each of the five configs; the fourth
`route-l.json ['s2048', 's4096', 's8192', 's16384', 's32768'] False merged 1302921 {'z': 0.0, 'above': 0.0}`,
`route-l-waived.json` the same with `True`, `route-l-to16384.json ['s2048', 's4096', 's8192',
's16384'] False merged 1302921 {'z': 0.0, 'above': 0.0}` and `route-l-to16384-waived.json` the
same with `True` (the last item is M4's x4 > 0, Kevin's answer to the review's S3); the
fifth the frozen reader, `41387150a60154f03e7ebf36a2dc6a70df269106355c097bb86f2b3ee5e0724f  tools/s1b_bp2/read.py`. Otherwise stop and ask Kevin
(the PR isn't on main yet, main has changed the engine or these Python files since the configs
were written, or the checkout has extra files under `engine/`, `app/` or `tools/`).

**2. A0: settings, tables and Mark 3's files.** Minutes. Every `tools.cloud` command below
writes the `--settings` flag out in full: zsh doesn't split `P="--settings ..."; cmd $P` into
two words.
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
- The bucket tables Mark 3 was trained with (Phase 6's, 138 MB; the launch uploads this folder,
  and the job refuses other sizes or sha256s), and Mark 3's run folder on this Mac:
  ```
  cd ~/pokerscribe && ls -l ~/abstraction/k200
  cd ~/pokerscribe && df -h ~ && ls -l ~/phase8/six-lean-1/
  ```
  The first must list `flop.abs` at 1449675 bytes, `turn.abs` at 14289343 and `river.abs` at
  123332276. Missing, empty or other sizes: stop and ask Kevin. Other files there are uploaded
  too (harmless, but write them down). The second is the free space and **the listing of Mark
  3's run folder on this Mac** (`../PLAN.md` section 11): write both down for the report;
  nothing here uses them (on 15 Dec it held only `strategy-1024000000.bps`).
- **Mark 3's files in the bucket** (the 2,048M and 4,096M files verified there on 15 Dec, checked
  again here). Both runs' folders must be empty (these are their first machines), and
  `six-lean-1` must hold the three files at their sizes (names not printed):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && for r in s1b-bp2-a0 s1b-bp2-route-l; do gcloud storage ls "gs://$B/runs/$r/" 2>/dev/null | wc -l; done
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(1024|2048|4096)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-a0.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/checkpoints/" | awk '/\.ckpt$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The first must print `0` twice. The second must print `strategy-1024000000.bps 5881958696`,
  `strategy-2048000000.bps 5881958696` and `strategy-4096000000.bps 5881958700` (the configs
  name these sizes; the job checks R+'s sha256 and records the other two's). The third lists
  Mark 3's checkpoints: write them down for the report (nothing here uses them; the plan's
  alternative A1, when M4's x4 > 0 fails, needs the 4,096M one, not verified yet: if it isn't
there, say so in the report). If the 2,048M or the 4,096M file is
  missing or another size, stop and tell Kevin: the plan's fallback (A0 on 2,048M only, M4's
  direct reading against R+) needs other configs, which are not written yet.

**3. A0: quota and the launch's dry run.** Seconds.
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
- The machine deletes itself at the end (`DELETE_WHEN_FINISHED`), so its service account needs
  the right to delete instances, or a finished machine only powers off and its disk bills until
  `cleanup`. Its roles, without printing names:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-a0.env && P=$(sed -n 's/^PROJECT=//p' $F) && S=$(sed -n 's/^SERVICE_ACCOUNT=//p' $F) && { [ -n "$S" ] || S="$(gcloud projects describe "$P" --format='value(projectNumber)')-compute@developer.gserviceaccount.com"; } && gcloud projects get-iam-policy "$P" --flatten=bindings --filter="bindings.members:serviceAccount:$S" --format='value(bindings.role)' | grep -xE 'roles/(owner|editor|compute\.admin|compute\.instanceAdmin(\.v1)?)' || echo "NO DELETE ROLE"
  ```
  It must print a role (`roles/editor`, say). `NO DELETE ROLE`: tell Kevin; the launch can still
  go ahead, and step 6's `leftovers` then finds the powered-off machine, which `cleanup --yes`
  deletes.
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

**4. A0: launch.** Tell Kevin first: "A0: Mark 3's 4,096M and 2,048M files against R+ at the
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

**5. A0: watch** every 15 minutes:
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
  exploiters (300) and the arena (60), in an order the job picks. On a healthy machine all 64
  run at once: the memory gate starts a shard while the available memory, less each running
  shard's expected peak (0.8 GB for a table or the arena, 1.0 GB for an exploiter, or 1.25 times
  the largest seen), stays above its 30 GB reserve, and 64 such shards need about 94 of the
  roughly 120 GB available. It holds starts back only if a kind's private peak passes about
  1.1 GB (the dry run's were 0.15 to 0.31 GB): then the run is slower, not wrong;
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
- `recover` exits before the run is done, or the cap stops the run (then step 6's downloads, and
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

**6. A0: on finish** (`recover-a0.log` ends with "finished: the run is done", and `recover` has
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

**7. Route L: checks before launch.**
- If the settings file is missing: copy the example there, then fill only its empty `PROJECT`,
  `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's: the same bucket, where Mark 3 is) with a small script that never prints the
  values and never edits that file. If it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/blueprint2/route_l/cloud-s1b-bp2-route-l.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
  It prints `filled 3` (nothing if the file was there already). Every `tools.cloud` command
  below writes the `--settings` flag out in full: zsh doesn't split `P="--settings ..."; cmd $P`
  into two words.
- Kevin's cap and config (step 0): the example has `BUDGET_USD=180` and `route-l.json`. With
  the per-dollar part waived, set `TRAINER_CONFIG` to `route-l-waived.json` (same folder); only
  if Kevin lowered the cap to $100, set `BUDGET_USD=100` and `TRAINER_CONFIG` to
  `route-l-to16384.json` or `route-l-to16384-waived.json`. Change nothing else than below.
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
- `cd ~/pokerscribe && ls -l ~/abstraction/k200`: the three sizes of step 2 (the launch uploads
  this folder; other files there are uploaded too: harmless, but write them down).
- Route L's folder in the bucket must still be empty:
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-route-l/" 2>/dev/null | wc -l
  ```
  It must print `0`.
- A0's rows against R+ in the bucket (step 6): the same counts again.
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env) && for c in fr wr; do gcloud storage ls "gs://$B/runs/s1b-bp2-a0/artifacts/s1b-bp2-r-$c-*.done.json" | wc -l; done
  ```
  It must print `40` and `60`.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env leftovers`:
  write down every machine listed and its type. Route L's own machine listed: stop and ask Kevin
  (it was launched already). Any machine of more than 8 vCPUs: stop and tell Kevin the run waits
  (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an image: stop
  and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env check`
  must end with "all checks passed". **The binding line is the global one:** the quota lines
  must include `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and
  "CPUS_ALL_REGIONS has room for 64 vCPUs". That line missing, a FIX line on it, or a limit
  other than 72: stop and tell Kevin the run waits. One C4A line must show room for 64 vCPUs
  as well: "C4A CPU quota in us-central1 has room for 64 vCPUs", or "... is N, room for 64
  vCPUs if no other C4A machine runs (usage not read)" with N at least 64 plus the CPUs of every
  live C4A machine you wrote down. Less, or a FIX line on it: stop and tell Kevin the run waits.
  The machine-type line must show c4a-highmem-64 with 512 GB.
- The service account's right to delete the machine, as in step 3 (without it a finished
  machine powers off and its 500 GB disk bills about $0.11 an hour, $79 a month, until
  `cleanup`):
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-route-l.env && P=$(sed -n 's/^PROJECT=//p' $F) && S=$(sed -n 's/^SERVICE_ACCOUNT=//p' $F) && { [ -n "$S" ] || S="$(gcloud projects describe "$P" --format='value(projectNumber)')-compute@developer.gserviceaccount.com"; } && gcloud projects get-iam-policy "$P" --flatten=bindings --filter="bindings.members:serviceAccount:$S" --format='value(bindings.role)' | grep -xE 'roles/(owner|editor|compute\.admin|compute\.instanceAdmin(\.v1)?)' || echo "NO DELETE ROLE"
  ```
  It must print a role. `NO DELETE ROLE`: tell Kevin; the launch can still go ahead, and step
  10's `leftovers` then finds the powered-off machine, which `cleanup --yes` deletes.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env launch --dry-run`
  must show "bundle ... config/<the config of step 0> ..."; a machine `c4a-highmem-64`, `SPOT`,
  with `--instance-termination-action=DELETE`, `boot-disk-size=500GB`, `hyperdisk-balanced`,
  `--boot-disk-auto-delete`, `--scopes=storage-rw,compute-rw`, `provisioned-iops=4000` and
  `provisioned-throughput=1000`; "price $2.3621/h (machine $2.2508, IP $0.0025, disk $0.1088)"
  (a little different with today's Spot price); and "cap $180.00 buys about 76.2 h" with "GCE
  deletes it after 3d4h12m15s of running" (about that), or with $100 "cap $100.00 buys about
  42.3 h". Otherwise stop and ask Kevin.

**8. Route L: launch.** Tell Kevin first: "Route L: six-lean with merged limps trained from
scratch on a 512 GB machine, read at 2,048M, 4,096M and each doubling by the plan's rules. The
central stop is at 16,384M after about 25 hours and $58 at $2.36 an hour; capped at $<cap>. The
first 30 minutes are the calibration: a speed, memory or checkpoint far off the plan ends the
run for about $2.5."
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env launch
```
Then ask Kevin to run in a second Terminal window, the Mac on power and awake for the next one
to three days:
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-route-l.env recover 2>&1 | tee -a ~/s1b-bp2/recover-route-l.log
```
If the Mac sleeps or `recover` stops, a preempted machine is deleted and nothing bills; the run
waits until `recover` runs again (the same command).

**9. Route L: watch** every 30 minutes (it is long and mostly quiet):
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
  machine deletes itself; go to step 10 and tell Kevin;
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
- `recover` exits before the run is done, or the cap stops the run (then step 11);
- no new trainer progress line for 75 minutes in training, no new reading line for 45 minutes in
  a reading, or no new job line for 45 minutes at any other time;
- a crash, an error, "refused" or a WARNING appears. The job refuses (exit 2) if a Mark 3 file
  or A0's rows aren't there or aren't theirs, if the engine or the Python files aren't the launch
  commit's, if the k200 tables aren't theirs, or if the config isn't the planned one. A new
  machine after a preemption unpacks the engine source and installs the pinned Rust even when
  it downloads the run's build (the review's M3), so a preemption in the first minutes doesn't
  strand the run; "the engine source ... is not on this machine" should not appear, and if it
  does, the run can't go on and a relaunch is Kevin's;
- the trainer crashes (`crashes` above 0 on `watch`): tools/cloud restarts it from its last
  checkpoint up to 3 times; tell Kevin at once and let it;
- a shard fails twice (a second "attempt 2 exited" line for the same shard), or more than three
  "attempt 1 exited" lines in one reading;
- an upload of a checkpoint or a stage file fails three times in a row ("upload of ... failed");
- the machine's memory passes 470 GB.

**10. Route L: on finish** (`recover-route-l.log` ends with "finished: the run is done", and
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

**11. If a cap or the calibration stopped a run.** Don't relaunch or resume. The calibration stop
is a planned end (`s1b-bp2-summary.json` has the calibration's figures): steps 10 and 12 as
written. A cap stop ends with no `"event":"done"` and `"complete": false`: what the run read so
far is what it measured, and the manager reads it. The time limit deletes the machine and its
disk; check `leftovers` as in step 10.

**12. Report.** Write `~/s1b-bp2/report.md` with, for each run:
- from `s1b-bp2-summary.json`: `complete`, `kind`, `phase`, `machine`, the stages and their files
  (`stages`: file, bytes, sha256), and for Route L `calibration` (the speed, the resident memory,
  the checkpoint's seconds and `passes`);
- for A0: step 2's listings (the bucket's Mark 3 files and checkpoints, and `~/phase8/six-lean-1`
  on this Mac with the free space: the plan's "listing of Mark 3's run folder on Kevin's Mac");
  step 3's quota and price lines; the launch and end times; every preemption and new machine;
  the job's failed attempts; step 6's counts; and A0's final cost line against its cap ($4.80);
- the decision lines with their times (Route L), and the time each phase started;
- from each run's `s1b-bp2-files.json`: the Mark 3 files' sizes and sha256s. R+'s must be
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, and the 4,096M file's must
  be the same in A0 and Route L (say so first, in bold, if not);
- from each run's `s1b-bp2-lbr6.json` and `s1b-bp2-bindings.json`: `cargo_version`. M4 pairs
  A0's exploiter rows against R+ with Route L's against L4096 deal by deal, so both runs' lbr6
  must come from the same Rust (both settings files pin `RUST_TOOLCHAIN=1.97.0`): if A0's and
  Route L's `lbr6` lines differ, say so first, in bold (`cd ~/pokerscribe && grep -h
  cargo_version ~/s1b-bp2/a0/s1b-bp2-lbr6.json ~/s1b-bp2/route-l/s1b-bp2-lbr6.json` prints
  both);
- the stage files' upload lines (bytes and seconds) and the first checkpoints' upload seconds;
- the bucket's size for Route L after the run (step 10) and its cost a month at about $0.02 a GB;
  the checkpoints stay until Kevin decides (not deleted by this session);
- `~/s1b-bp2/sha256.txt` (every downloaded file's sha256);
- Route L's final cost line against its cap ($180);
- the leftovers after each run, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, new machines, restarts, retried shards,
  warnings, what Kevin decided);
- each run's launch and end times, and `git rev-parse --short HEAD`.

Don't read the readings' figures or add them up: the manager's session reports them from the
folder. Check the file for any project, bucket or account name, then tell Kevin it is ready to send
to the manager session with the folder zipped, leaving out A0's run folder if the appendix's Mac
path made one (Mark 3's files are in it):
```
cd ~ && zip -q -r s1b-bp2.zip s1b-bp2 -x 's1b-bp2/a0-run/*'
```
Say that A0 says whether Mark 3's longer-trained files beat R+, and Route L
trains and reads a new base by the plan's rules; neither promotes anything (S1b's gate judges the
searcher built on the result). The final reading and the leaf build are the next run, with their
own brief and cap ($30); that run's job is not built yet, and it gets its own dry run and a
fresh independent review before launch.

## Appendix: A0 on this Mac instead

Only if Kevin has made room on the Mac and chooses it (decision 3's Mac option): no machine, the
job run directly in Terminal, about 8 hours by the plan's estimate, plus about $0.71 of internet
egress for each of Mark 3's 2,048M and 4,096M files the Mac doesn't have (at most $1.41; on 15
Dec it had only the 1,024M file and about 1 GB free). It needs 16 GB free with neither file
there; step M2 checks. Steps M2 to M6 replace steps 2 to 6; its results land in the same bucket
folder (`s1b-bp2-a0`, step M6's upload), so Route L's steps don't change. Its config is
`~/s1b-bp2/a0-mac.json`, written by `make_config a0-local` (`a0.json`'s reading with this Mac's
paths and cores); it needs no settings file (the bucket's name comes from
`~/.config/pokerscribe/cloud-phase8-calibration.env`), and its run folder `~/s1b-bp2/a0-run/`
stays on the Mac. Step M3 is the one exception to the rule against downloading a strategy file:
Mark 3's 2,048M and 4,096M files, when the Mac lacks them. In step 12's report, A0's items are
then: step M2's listing of `~/phase8/six-lean-1` and the free space; which Mark 3 files were
linked and which downloaded, and the egress; the build lines (cargo version, minutes); the
start, every stop and restart (with `--cores` if used) and the end, with times; the job's
failed attempts; memory pressure if it went red; and step M6's upload line and counts.

**M2. A0 on the Mac: room, tools and Mark 3's files.** Seconds. Close other apps first; keep the
Mac plugged in, with the lid open, until step M6 is done (`caffeinate -i` stops idle sleep only: on
3 Dec the Mac slept on battery with the lid closed and a run had nothing to show after 9.5 hours,
`../../../s0/mac_mark3/RESULT.md` section 4).
```
cd ~/pokerscribe && df -h ~ && cargo --version && .venv/bin/python --version && gcloud --version | head -1
cd ~/pokerscribe && ls -l ~/phase8/six-lean-1/ ~/abstraction/k200
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && gcloud storage ls "gs://$B/runs/s1b-bp2-a0/" 2>/dev/null | wc -l
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(1024|2048|4096)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/checkpoints/" | awk '/\.ckpt$/ {n = split($NF, p, "/"); print p[n], $1}'
```
- The first: the free space (`Avail`), then a cargo version, Python 3.10 or later and a gcloud
  version. No cargo (`command not found`): stop and tell Kevin that A0's job builds two Rust
  programs here and needs Rust (https://rustup.rs); installing it is his call.
- The second is **the listing of Mark 3's run folder on this Mac** (`../PLAN.md` section 11,
  not verified until now): write all of it down for the report. It must show
  `strategy-1024000000.bps` at 5881958696 bytes; `strategy-2048000000.bps` (5881958696) and
  `strategy-4096000000.bps` (5881958700) may be there or not. Then `flop.abs` at 1449675 bytes,
  `turn.abs` at 14289343 and `river.abs` at 123332276 in `k200`. R+ or a k200 table missing or
  another size: stop and ask Kevin.
- The room A0 needs: 16 GB free if neither the 2,048M nor the 4,096M file is in
  `~/phase8/six-lean-1`, 10 GB if one is, 4 GB if both are (each download is 5.9 GB; the Rust
  builds take about 3 GB; the results tens of MB). Less: stop and ask Kevin. Never delete
  anything to make room unless he names it.
- The third must print `0` (A0's folder in the bucket is empty: nothing was uploaded yet). The
  fourth must print `strategy-1024000000.bps 5881958696`, `strategy-2048000000.bps 5881958696`
  and `strategy-4096000000.bps 5881958700`. If the 2,048M or the 4,096M file is missing or
  another size in the bucket and not on the Mac either, stop and tell Kevin: the plan's
  fallback (A0 on 2,048M only, M4's direct reading against R+) needs other configs, which are not
  written yet. The fifth lists Mark 3's checkpoints: write them down for the report (nothing here
  uses them; the plan's alternative A1, when M4's x4 > 0 fails, needs the 4,096M one, not verified
  yet).

**M3. A0 on the Mac: Mark 3's files in the run folder.** The job reads its three files from its
folder, `~/s1b-bp2/a0-run/`. Each file the Mac has is linked there (no copy); each it lacks is
downloaded from the bucket. Before a download, tell Kevin: "A0 needs Mark 3's <2,048M and/or
4,096M> file from the bucket: 5.9 GB of internet egress each, about $0.71 each, a few minutes to
half an hour each."
```
cd ~/pokerscribe && mkdir -p ~/s1b-bp2/a0-run && for n in 1024 2048 4096; do f=~/phase8/six-lean-1/strategy-${n}000000.bps; if [ -f $f ] && [ ! -e ~/s1b-bp2/a0-run/strategy-${n}000000.bps ]; then ln -s $f ~/s1b-bp2/a0-run/ && echo "linked $n"; fi; done
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && for n in 2048 4096; do f=strategy-${n}000000.bps; [ -e ~/s1b-bp2/a0-run/$f ] || caffeinate -i gcloud storage cp "gs://$B/runs/six-lean-1/artifacts/$f" ~/s1b-bp2/a0-run/; done
cd ~/pokerscribe && python3 -c 'import os; d = os.path.expanduser("~/s1b-bp2/a0-run/"); [print(n, os.path.getsize(d + n), "linked" if os.path.islink(d + n) else "downloaded") for n in sorted(os.listdir(d)) if n.endswith(".bps")]'
```
The first prints `linked 1024` and a line for each other file the Mac has; the second downloads
the rest (nothing if none is missing); write down which were downloaded, for the egress. The
third must print `strategy-1024000000.bps 5881958696 linked`,
`strategy-2048000000.bps 5881958696 ...` and `strategy-4096000000.bps 5881958700 ...`. A
downloaded file of another size: delete that one file in `~/s1b-bp2/a0-run/` and run the second
command again; another size a second time, or a linked file of another size: stop and ask
Kevin. The job checks R+'s sha256 at every start and records the other two's at the first.

**M4. A0 on the Mac: the build and the config.** 5 to 15 minutes, in the window.
```
cd ~/pokerscribe && caffeinate -i cargo build --release --locked -p blueprint --manifest-path engine/Cargo.toml > ~/s1b-bp2/build-blueprint.log 2>&1 && ls -l engine/target/release/blueprint && echo BUILD OK || tail -25 ~/s1b-bp2/build-blueprint.log
cd ~/pokerscribe && .venv/bin/python -m tools.s1b_bp2.make_config a0-local ~/s1b-bp2/a0-mac.json --tables ~/abstraction/k200 --cargo "$(command -v cargo)" --slots 6
cd ~/pokerscribe && python3 -c 'import json, os; a = json.load(open(os.path.expanduser("~/s1b-bp2/a0-mac.json"))); b = json.load(open("docs/research/runs/s1b/blueprint2/route_l/a0.json")); k = ("about", "build", "tables", "sources", "bindings", "slots", "memory"); print(set(a) == set(b) and all(a[x] == b[x] for x in b if x not in k), a["tables"]["files"] == b["tables"]["files"], a["sources"]["engine"]["digest"] == b["sources"]["engine"]["digest"], a["sources"]["python"] == b["sources"]["python"], a["slots"], a["bindings"]["library"])'
```
The first ends with the binary's line and `BUILD OK`; anything else (25 lines of the build's
log): stop and send Kevin what it printed. The second prints `wrote .../s1b-bp2/a0-mac.json`.
The third must print `True True True True 6 libpokerscribe_engine.dylib`: A0's reading,
conditions, seeds, files and tables exactly `a0.json`'s, the engine and the Python files the
checked ones; only this Mac's paths, cargo, bindings and cores differ. Anything else: stop and
ask Kevin.

**M5. A0 on the Mac: the run.** About 8 hours (the plan's estimate for this Mac; it may take
longer), in the background. Tell Kevin first: "A0: Mark 3's 4,096M and 2,048M files against R+ at
the seven tables, with the two exploiters and the arena, on this Mac, about 8 hours. Keep it
plugged in with the lid open. Route L follows it."
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python -m tools.s1b_bp2.job --config ~/s1b-bp2/a0-mac.json --checkpoint-dir ~/s1b-bp2/a0-run --engine ~/pokerscribe/engine/target/release/blueprint >> ~/s1b-bp2/a0-run.log 2>&1 &
```
Terminal prints a line like `[1] 12345` and gives the prompt back; a first log line `nohup:
can't detach from console` is harmless. Check on it every 30 minutes:
```
cd ~/pokerscribe && pgrep -fl tools.s1b_bp2.job; ls ~/s1b-bp2/a0-run | grep -c 'done\.json$'; grep -c 'exited with status' ~/s1b-bp2/a0-run.log; grep '^{' ~/s1b-bp2/a0-run.log | tail -2
```
It prints the job's process while it runs (nothing once it has ended), the shards done (of
2,460), the failed attempts so far and the job's last two lines. Healthy:
- first `{"cores":6,"event":"started",...,"kind":"readings","phase":"launch"}`, then
  `{"event":"step","state":"done","step":"sources"}` after a few minutes (it reads the three
  files for their sha256s), `{"event":"step","state":"running","step":"bindings"}` and `done`
  (the Python bindings, built here: 5 to 15 minutes the first time), the same for `lbr6` (a few
  minutes), then `{"cores":6,"event":"step","shards":2460,"step":"reading-r"}`;
- then `{"event":"reading","shards":2460,"shards_done":N}` rising, with the done count: the
  tables (2,100 shards), the exploiters (300) and the arena (60), in an order the job picks;
- at the end `{"decision":null,"event":"step",...,"state":"read","step":"reading-r"}` and
  `{"event":"done","outcome":{"end":"read",...,"rule":"a0"},"summary":"s1b-bp2-summary.json"}`,
  and the process gone;
- in Activity Monitor (Memory), memory pressure green or yellow. This Mac has no `/proc`, so the
  job's own memory gate is off here: the 6 shards at once are the only bound (each maps the
  strategy files rather than loading them, under half a GB of its own on 4 Dec).

**To stop and start it again**: `cd ~/pokerscribe && pkill -TERM -f tools.s1b_bp2.job` stops
every shard and the job (its last line `{"event":"stopped on SIGTERM"}`). Step M5's command, run
again, checks everything again, keeps every shard done and plays only the rest (the dry run
checked this). Do so after the Mac slept or restarted, or Terminal was closed (the process gone
and no `"event":"done"` line). If memory pressure stays red for more than a few minutes, stop
it and start it again with ` --cores 4` added at the end of step M5's command (fewer shards at
once; the config is the same).

**Stop and ask Kevin** if:
- a line with "refused" (the job exits 2 before playing if a Mark 3 file isn't its size, R+
  isn't its sha256, the engine or the Python files aren't the checked ones, or the k200 tables
  aren't theirs), or a build fails (exit 1: send `tail -25 ~/s1b-bp2/a0-run.log`);
- a shard fails twice (a second "attempt 2 exited" line for the same shard): the job records it,
  goes on with the others and exits 2 at the end, naming it. Tell Kevin at once and let it
  finish;
- more than three "attempt 1 exited" lines (something systematic);
- the process is there but no new line for an hour after `"step":"reading-r"`.

**M6. A0 on the Mac: on finish** (the `"event":"done"` line, and `pgrep` prints nothing). The
summary and the read files, then the results folder (every shard's files and the job's records; no
strategy file and no build), its upload to the bucket for Route L, and the count Route L needs:
```
cd ~/pokerscribe && python3 -c 'import json, os; d = os.path.expanduser("~/s1b-bp2/a0-run/"); s = json.load(open(d + "s1b-bp2-summary.json")); f = json.load(open(d + "s1b-bp2-files.json")); print(s["complete"], s["kind"], s["phase"]); [print(k, v["bytes"], v["sha256"][:12]) for k, v in sorted(f.items())]'
cd ~/pokerscribe && python3 -c 'import os, shutil; s = os.path.expanduser("~/s1b-bp2/a0-run/"); d = os.path.expanduser("~/s1b-bp2/a0/"); os.makedirs(d, exist_ok=True); n = [f for f in os.listdir(s) if f.startswith("s1b-bp2-r-") or (f.startswith("s1b-bp2-") and f.endswith(".json"))]; [shutil.copy2(s + f, d + f) for f in n]; print(len(n), "files,", sum(os.path.getsize(d + f) for f in n) // 2**20, "MB,", sum(f.endswith(".done.json") for f in n), "done")'
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && caffeinate -i gcloud storage cp "$HOME/s1b-bp2/a0/*" "gs://$B/runs/s1b-bp2-a0/artifacts/" 2>&1 | tail -2
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && for c in fr wr; do gcloud storage ls "gs://$B/runs/s1b-bp2-a0/artifacts/s1b-bp2-r-$c-*.done.json" | wc -l; done; gcloud storage ls "gs://$B/runs/s1b-bp2-a0/artifacts/" | wc -l
```
The first must print `True readings launch`, then the three files with their sizes and the
first 12 hex digits of their sha256s (R+'s `0b20bc0bfff9`). The second prints about 7,390 files,
tens of MB, and `2460 done`. The third ends with gcloud's count of the files copied (the quotes
matter: gcloud expands the `*` itself). The fourth must print `40`, `60`, then the second's file
count. Anything else: stop and ask Kevin. If the job exited 2 naming a failed shard, do the first
two anyway and stop before the upload: Route L waits for Kevin. The run folder stays as it is;
deleting the downloaded Mark 3 files (11.8 GB at most) is Kevin's call, after the report.
