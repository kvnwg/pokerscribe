# S1b's full run on search: the Mac commands

The commands Kevin (or a local Claude Code session on his Mac, in `~/pokerscribe`) would run for
each launch of `PLAN.md`, **once the manager has sent the launch message with Kevin's cap**.
Nothing here is to be run before that. Every command starts with `cd ~/pokerscribe && `, so
each one works on its own in a new Terminal window. The job's docstring
(`tools/s1b_launch/job.py`) has every step it takes on the machine.

| | A, the bench | B, the leave-one-out | C, the gate | D0, the image dry run |
| --- | --- | --- | --- | --- |
| Run (machine `ps-<run>`) | `s1b-launch-bench` | `s1b-launch-loo` | `s1b-launch-gate` | `s1b-launch-d0` |
| Settings | `~/.config/pokerscribe/cloud-s1b-launch-bench.env` | `...-loo.env` | `...-gate.env` | `...-d0.env` |
| Config (made on the Mac) | `~/s1b-launch/bench/bench.json` | `~/s1b-launch/loo/loo.json` | `~/s1b-launch/gate/gate.json` | `~/s1b-launch/d0/d0.json` |
| Folder on the Mac | `~/s1b-launch/bench` | `~/s1b-launch/loo` | `~/s1b-launch/gate` | `~/s1b-launch/d0` |
| Cap (`BUDGET_USD`) | Kevin's (PLAN.md proposes $5 with the kept leaf, $21 if built) | Kevin's, from A's projection | Kevin's, from A's projection | Kevin's (PLAN.md proposes $3) |

The machine is c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 320 GB disk, for every launch.

**Rules, for every launch**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after the cap stops
  a run.
- Nothing is read early or twice (PLAN.md, "The reading"). Never download `r0s-kept-*` or
  `part-*.leafpart` to the Mac (119 GB and 118 GB of egress).
- On anything unexpected, stop and ask Kevin. Never touch another run's machine or folder in the
  bucket (`six-lean-1` and r0_search's runs are only read).
- Don't commit or push. Rule 4 holds: the programs play only each other, on a rented machine;
  nothing talks to any poker site.

## 1. Pull and check the checkout

The config records this checkout's engine and Python digests; the job refuses (exit 2) on a
machine whose files differ. `make_config` refuses a checkout with changes.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && python3 -m pytest -q tools/s1b_launch/tests 2>&1 | tail -1
```
The first prints nothing after the pull, the second `... passed` with no failure (the tests need
the repo's dev requirements; if pytest is missing, skip it and say so). Then the files Mark 3
was trained with:
```
cd ~/pokerscribe && ls -l ~/abstraction/k200
```
It must list `flop.abs` at 1449675 bytes, `turn.abs` at 14289343 and `river.abs` at 123332276.
Otherwise stop and ask Kevin.

## 2. Make the launch's config

**The kept leaf tables.** `K` is the run that holds r0_search's kept tables (`r0s-kept-*`) and
their records. Take it from r0_search's judged report: `s1b-r0s-judged` under its route A, its
separate build run under route B (not named yet). If r0_search kept no tables, `K` is empty, A
builds the leaf, and every `--kept` below is left out. With a `K`, fetch its two small records
once (a few kilobytes, inside the bucket's region):
```
cd ~/pokerscribe && K=s1b-r0s-judged && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-phase8-calibration.env) && mkdir -p ~/s1b-launch/kept && gcloud storage cp "gs://$B/runs/$K/artifacts/s1b-r0s-leaf.json" "gs://$B/runs/$K/artifacts/s1b-r0s-pfleaf.json" ~/s1b-launch/kept/ && ls ~/s1b-launch/kept
```
It lists the two records. Then the config: `--searcher` is option B's answer ([B]). Each
command prints the launch's projection (CPU hours, machine hours, dollars, and each condition's
size): write it down and compare it with the cap. `make_config --kept` refuses records of
another build (other deals or seed, not done, or no kept copy).
```
cd ~/pokerscribe && mkdir -p ~/s1b-launch/bench && python3 -m tools.s1b_launch.make_config --phase bench --searcher S --kept ~/s1b-launch/kept --out ~/s1b-launch/bench/bench.json
```
For B, after A's results are downloaded (step 7) and A's reading has no stop (PLAN.md, "Stops"),
with Kevin's sizes ([LOO]; the defaults are 10,800 hands a table and 12,000 deals):
```
cd ~/pokerscribe && mkdir -p ~/s1b-launch/loo && python3 -m tools.s1b_launch.make_config --phase loo --searcher S --bench ~/s1b-launch/bench/results --kept ~/s1b-launch/kept --loo-hands 10800 --loo-deals 12000 --out ~/s1b-launch/loo/loo.json
```
For C, after B's reading (add `--without m`, for example, for a component B dropped; with
Kevin's [EDGE], [PAIRED] and [REG]; `--paired-sd` from A's reading, `exploiters`):
```
cd ~/pokerscribe && mkdir -p ~/s1b-launch/gate && python3 -m tools.s1b_launch.make_config --phase gate --searcher S --edge 10 --bench ~/s1b-launch/bench/results --kept ~/s1b-launch/kept --exploiters unpaired --regression-hands 6000 --out ~/s1b-launch/gate/gate.json
```
Write `--searcher S_pf` for S_pf throughout, and leave `--kept ...` out everywhere if A built
the leaf (B and C then take A's parts). For D0 (PLAN.md, "The pipeline"), a `--tiny` config on
Mark 3 with the full run's memory budget, taking the leaf tables by A's route: the kept copies,
```
cd ~/pokerscribe && mkdir -p ~/s1b-launch/d0 && python3 -m tools.s1b_launch.make_config --phase bench --searcher S_pf --tiny --full-memory --kept ~/s1b-launch/kept --out ~/s1b-launch/d0/d0.json
```
or, if r0_search kept none, 2,000-deal tables built on the machine:
```
cd ~/pokerscribe && mkdir -p ~/s1b-launch/d0 && python3 -m tools.s1b_launch.make_config --phase bench --searcher S_pf --tiny --full-memory --leaf-deals 2000 --pfleaf-deals 2000 --out ~/s1b-launch/d0/d0.json
```

## 3. The settings file

Once per launch: copy the example, fill `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from the
calibration's settings with a script that never prints them, and set the launch's lines from
`L` (the launch: `bench`, `loo`, `gate` or `d0`) and `K` (step 2; empty if A builds the leaf):
`RUN_NAME`, `TRAINER_CONFIG`, `REUSE_ARTIFACTS` (Mark 3, and the kept tables or A's parts),
`ARTIFACTS_GB` (120 only for an A that builds the leaf and uploads its parts) and, for D0,
`ARTIFACT_PATTERNS=s1b-launch-*` (a 2,000-deal leaf is a check: its parts are never uploaded).
Here for A with the kept leaf:
```
cd ~/pokerscribe && L=bench && K=s1b-r0s-judged && F=~/.config/pokerscribe/cloud-s1b-launch-$L.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && cp docs/research/runs/s1b/launch/cloud-s1b-launch.env.example "$F" && python3 - "$F" "$C" "$L" "$K" <<'EOF'
import sys
f, c, launch, kept = sys.argv[1:]
vals = {}
for line in open(c):
    k, _, v = line.rstrip("\n").partition("=")
    if k in ("PROJECT", "BUCKET", "SERVICE_ACCOUNT") and v:
        vals[k] = v
mark3 = "six-lean-1:strategy-1024000000.bps"
leaf = (f",{kept}:r0s-kept-*" if kept else
        ",s1b-launch-bench:part-*.leafpart" if launch in ("loo", "gate") else "")
vals.update(RUN_NAME=f"s1b-launch-{launch}",
            TRAINER_CONFIG=f"~/s1b-launch/{launch}/{launch}.json",
            REUSE_ARTIFACTS=mark3 + leaf,
            ARTIFACTS_GB="120" if launch == "bench" and not kept else "2")
if launch == "d0":
    vals["ARTIFACT_PATTERNS"] = "s1b-launch-*"
out = []
for line in open(f):
    k, _, v = line.rstrip("\n").partition("=")
    out.append(f"{k}={vals[k]}\n" if k in vals else line)
open(f, "w").writelines(out)
print("filled", len(vals))
EOF
```
It prints `filled 7` (`filled 8` for D0; nothing if the file was there already: then don't
overwrite it). Then, in that file, by hand:
- `BUDGET_USD=` Kevin's cap for this launch;
- `SPOT_PRICE_PER_HOUR`: today's Spot price of c4a-highmem-64 in us-central1, if Kevin has it.

Then check it, without printing values:
```
cd ~/pokerscribe && L=bench && F=~/.config/pokerscribe/cloud-s1b-launch-$L.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT|BUDGET_USD)=.+' $F && grep -E '^(RUN_NAME|TRAINER_CONFIG|REUSE_ARTIFACTS|ARTIFACTS_GB|ARTIFACT_PATTERNS|BUDGET_USD)=' $F
```
It must print `4`, then the six lines as intended.

## 4. Checks before the launch

```
cd ~/pokerscribe && L=bench && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-launch-$L.env) && gcloud storage ls "gs://$B/runs/s1b-launch-$L/" 2>/dev/null | wc -l
cd ~/pokerscribe && L=bench && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-launch-$L.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/\.bps$/ {print $1}'
cd ~/pokerscribe && L=bench && K=s1b-r0s-judged && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-launch-$L.env) && gcloud storage ls -l "gs://$B/runs/$K/artifacts/r0s-kept-*" | awk '/r0s-kept/ {n = split($NF, p, "/"); print $1, p[n]}'
```
The first prints `0` (a new run), the second `5881958696`. The third (with a `K` only) prints
two sizes and names, `r0s-kept-strategy-1024000000.bps.leaf` and `.pfleaf`, each at the `bytes`
of its record in `~/s1b-launch/kept`. Otherwise stop and ask Kevin. Then:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env leftovers
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env check
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env launch --dry-run 2>&1 | grep -v '^would upload .*/python/'
```
- `leftovers`: write down every machine listed. This run's own machine, or any machine of more
  than 8 vCPUs: stop and tell Kevin (the global quota is 72 and this machine needs 64).
- `check` ends with "all checks passed", with room for 64 vCPUs in `CPUS_ALL_REGIONS` and in
  C4A, and the trainer's 460 GB fitting c4a-highmem-64's 512 GB with 10% to spare.
- `launch --dry-run` shows: "bundle ... (build mode, about 148 MB): config/<launch>.json,
  engine-src.tar.gz, python-requirements.txt, run.json, supervisor.py, about 213 trainer
  file(s) under files/"; `files/k200/` with the three tables; a `gcloud beta compute instances
  create ps-s1b-launch-<launch>` line with `c4a-highmem-64`, `SPOT`, `boot-disk-size=320GB`,
  `hyperdisk-balanced`, `provisioned-iops=4000` and `provisioned-throughput=1000`; "price
  $2.3423/h" (or today's); and "cap $X buys about N h". If N is under the launch's slow estimate
  (step 2's projection at the slow factor, PLAN.md, "The money"), tell Kevin before launching.

Tell Kevin before launching: the launch, its central estimate and its cap.

## 5. Launch and keep it going

```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env launch
```
Then, in a second Terminal window, with the Mac on power and awake (the recovery loop restarts
the machine after a Spot preemption and must outlive the session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env recover 2>&1 | tee -a ~/s1b-launch/bench/recover.log
```

## 6. Watch

Every 15 minutes for A and D0, every 30 minutes for B and C:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env logs -n 5
cd ~/pokerscribe && tail -5 ~/s1b-launch/bench/recover.log
```
Healthy:
- the first 15 to 25 minutes: boot, the Rust build of `search`, the k200 tables, the pinned
  wheel, then `reusing` Mark 3 (and the kept tables, 119 GB, a few minutes);
- the job's lines: `"step":"sources"` done (Mark 3's and the tables' sha256s, a minute or two),
  `"step":"bindings"` done (a Rust build, a few minutes), `"step":"leaf"` (with the kept copy:
  `"state":"done"` after its sha256, about 2 minutes; built: the leaf job's part lines for 4 to 7
  hours; in B and C with A's parts: the table file put together again, minutes),
  `"step":"pfleaf"` with S_pf, then `"step":"pool"` with the launch's shards;
- then `{"iterations": shards done, "target_iterations": shards}` rising: the longest shards
  first (LBR6 against C);
- memory on `watch`'s line under about 470 GB;
- artifacts growing (`s1b-launch-*.done.json`, `.json`, `.csv`), no failed uploads;
- cost rising about $2.34 an hour;
- a shard that fails once is run again ("attempt" lines in the logs): write each down;
- a restart after a preemption is normal: the job finds its results and runs again only the
  shards that were running.

**Stop and ask Kevin** if: `recover` exits before the run is done; the cap stops the run; no new
job line for 45 minutes before the pool or no new progress for 60 minutes in it; "refused", a
crash, an exit 2, a repeated failed upload or a WARNING appears; a shard fails twice (the job
records it, finishes the others and exits 2: let it finish); more than three retried shards; the
machine's memory passes 480 GB.

## 7. On finish

When `recover.log` ends with "finished: the run is done" (or the cap stopped it and `recover`
has exited):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env artifacts --download ~/s1b-launch/bench/results --only 's1b-launch-*'
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-launch-bench.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-launch/bench/results/s1b-launch-* > ~/s1b-launch/bench/sha256.txt && wc -l ~/s1b-launch/bench/sha256.txt
```
`watch` gives the final cost; `cleanup` deletes the machine and its disk and keeps the bucket
(with A's parts, if it built the leaf: B and C reuse them). If the cap stopped the run, don't
relaunch: the shards done are what the launch measured, and the manager decides.

## 8. Read

Once, after the download, with the same config:
```
cd ~/pokerscribe && python3 -m tools.s1b_launch.read --config ~/s1b-launch/bench/bench.json --results ~/s1b-launch/bench/results --out ~/s1b-launch/bench/reading.json > /dev/null; echo "exit $?"
```
`exit 0` means read; `exit 2` with "not read: ..." means a shard or the summary is missing (tell
Kevin; nothing is read in part). For A, compare the reading's rates and private peaks with the
projection, and run step 2's next `make_config`: its projection, from A's measured rates, is the
figure Kevin caps B and C on. For B, each component's verdict (KEEP, DROP, REFER) and every
regression that triggered. For C, `verdict` (PASS or FAIL), each condition's figures in both
runs, and `reported` (C against R0's regressions, the rake, the decision speed).

## 9. Report

Write `~/s1b-launch/<launch>/report.md`:
- the projection from step 2 and the final cost line;
- from `s1b-launch-summary.json`: `complete`, the shards (planned, done, failed), and by
  condition the CPU seconds a unit and the private peaks;
- from `s1b-launch-sources.json`: Mark 3's sha256, which must equal
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` (say so first, in bold, if
  not);
- from `s1b-launch-leaf.json` (and `-pfleaf.json`): the file's sha256 and the tables sha256 with
  their bytes (`tables_sha256`, `tables_bytes`: B and C must match A's), and `from` with the
  kept copy;
- the reading's `verdict` lines (B and C), or A's stops (PLAN.md, "Stops");
- `sha256.txt`, the leftovers after cleanup (kind and dollars a month, names replaced), every
  incident with its UTC time, the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready for the
manager session with the folder zipped, without `results/part-*` (none should be there):
```
cd ~ && zip -q -r s1b-launch-bench.zip s1b-launch/bench
```
