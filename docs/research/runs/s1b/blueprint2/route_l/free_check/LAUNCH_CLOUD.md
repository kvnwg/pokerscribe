# S1b Route L free check: the training on cloud machines (launch brief)

Kevin's decision of 15 Dec 2026 (through the manager): the free check's **training** is paid for
on cloud machines to save time, his explicit waiver of safeguard 2's "$0" for this check only.
Its content stays as `plan.json` pre-registers it: the two arms (Vlm, seed 1,302,939; C, seed
1,302,940), their pinned specs, 1,024M iterations each, the same readings, read once at $0 in
the container. `plan.json`, amendments 1 and 2, record what the cloud changes (amendment 2: the
machine paths below, by the project's CPU quota) and why the readings stay valid. This
container's Vlm and the second container's C keep training meanwhile, the $0 fallback, until the
cloud files are in.

## The run

- **Three paths, by the project's CPU quota** (the manager, 15 Dec: 72 vCPUs in all regions, a
  request for 136 being filed; C4A in us-central1: 136). Step 0 reads the quota and picks:

  | Path | Machines | When | End after launch | Cost |
  |---|---|---|---|---|
  | **S, the default** | one `c4a-highcpu-64` at a time: Vlm, then C | at least 64 vCPUs free in all regions | about 2.7 h (3.3 h slow), plus the minutes between Vlm's end and C's launch | about $4.1 ($5.0 slow) |
  | **P** | two `c4a-highcpu-64` at once | at least 128 free (a quota of 136) | about 1.6 h (2.0 h slow) | about $4.1 ($5.0 slow) |
  | **P32** | two `c4a-highcpu-32` at once (this brief's first version) | at least 64 free (fits 72) | about 2.8 h (3.5 h slow) | about $3.6 ($4.7 slow) |

  P32 fits today's quota as well and costs about $0.5 less than S for about the same end (it
  pays the boot and build on two smaller machines); the manager or Kevin picks P32 over S if
  they want it (raised once, in #261). Without that choice, S.
- Every path: Spot, us-central1, 100 GB Hyperdisk Balanced; the same run names (so the same
  bucket folders), trainer configs, caps and clean-up. The trainer needs about 10 GB (9.6 GB at
  its peak here); a 64-vCPU machine has 128 GB, a 32-vCPU one 64.
- **The validated pipeline, nothing new on the machine**: `tools/cloud` with the blueprint
  crate's cloud trainer built on the machine from this checkout (`TRAINER_MODE=build`), as Mark 3
  ran it; its config (`cloud/vlm.json`, `cloud/c.json`) is the pinned spec with the machine's
  tables path, stage files from 16M doubling to 1,024M, a checkpoint every 15 minutes; Rust
  1.97.0 on both (`RUST_TOOLCHAIN`, the release the checks here used). This PR
  added the clean-up settings (`TERMINATION_ACTION=DELETE`, `DELETE_WHEN_FINISHED`), so a $0 dry
  run was done (below).
- **As many threads as the machine's vCPUs** (`TRAINER_ARGS=--threads 64` on S and P, 32 on
  P32) instead of the spec's 4, the same for both arms (never one arm on 32 and the other on 64;
  `accept.py` refuses that); a run on several threads depends on timing anyway; Route L trains
  on 64.
- **Stage files back by git, encrypted**: the readings need each arm's 16M and 1,024M files
  (933 MB each). Kevin's Mac reads them from the bucket and `cloud/relay.py` carries them, xz
  compressed and encrypted for this container's key, on a temporary branch (about 50 to 100 MB
  a file); nothing is stored on the Mac. As lab_n's files went (`runs/s1b/b_lab/cloud/CLOUD.md`).

## Cost and caps

The same caps on every path: **$4.80 for Vlm, $3.20 for C, $8.00 together.**

| 64 vCPUs (S, P) | Vlm | C | Both |
|---|---|---|---|
| Speed (estimate) | about 241,000 it/s | about 410,000 it/s | |
| Training to 1,024M | about 1.2 h (1.5 h slow) | about 0.7 h (0.9 h slow) | |
| Boot, build, uploads | about 25 min | about 25 min | |
| Cost at $1.5133/h | about $2.4 ($3.0 slow) | about $1.7 ($2.0 slow) | about $4.1 ($5.0 slow) |
| **Cap (`BUDGET_USD`)** | **$4.80** (buys 3.2 h) | **$3.20** (buys 2.1 h) | **$8.00** |

| 32 vCPUs (P32) | Vlm | C | Both |
|---|---|---|---|
| Speed (estimate) | about 120,000 it/s | about 205,000 it/s | |
| Training to 1,024M | about 2.4 h (3.1 h slow) | about 1.4 h (1.8 h slow) | |
| Boot, build, uploads | about 25 min | about 25 min | |
| Cost at $0.7904/h | about $2.2 ($2.8 slow) | about $1.4 ($1.8 slow) | about $3.6 ($4.7 slow) |
| **Cap (`BUDGET_USD`)** | **$4.80** (buys 6.1 h) | **$3.20** (buys 4.0 h) | **$8.00** |

- Prices (the launches' dry runs printed them): Spot $1.4459 an hour for the c4a-highcpu-64 (27
  Nov 2026, as A0's and Route L's settings) and half that, $0.7229, for the c4a-highcpu-32; IP
  $0.0025; disk $0.0649 (100 GB, 4,000 IOPS, 1,000 MiB/s). So $1.5133 and $0.7904 an hour.
- Speeds: Mark 3 (the C-type tree on 64 threads) ran at 410,000 it/s, and C on 32 at about half;
  Vlm's tree is about 1.70 times slower than C's (the crossover's measure; 241,000 is Route L's
  central speed too), and Vlm here gets 13,000 to 17,000 it/s on 4 threads. "Slow" is 30% slower
  throughout. On 64 vCPUs each cap still covers a run more than twice as slow as the estimate.
- Besides the machines: about $0.45 for reading the four stage files out of Google (3.7 GB at
  $0.12 a GB), and the bucket's storage (about 18 GB a run) at about $0.03 a day until it is
  cleaned up.
- **Kevin approves the two caps** ($8.00 together). Each arm alone would be a small run (at most
  $5), but they are one experiment, which the rule says not to split to qualify; it is under the
  $10 that would need an independent review. The caps are the machines' own limit: GCE deletes
  each machine when its cap's hours are used, whatever else happens.
- **Quota**: S takes 64 of the 72 vCPUs in all regions while a machine runs, P 128 (it needs the
  quota of 136), P32 64; C4A in us-central1 (136) holds any of them. On every path nothing else
  of more than 8 vCPUs may run meanwhile: **A0 (64 vCPUs) waits until the free check's machines
  are gone**; it can run while the readings run here.

## The $0 dry runs (done 15 Dec, in the container)

- `cloud/dry_run/rehearse.json` (`cloud/rehearse.py`): the real supervisor ran this branch's
  trainer on vlm.json with the six-test menu and small stages. Part 1, tools/cloud's dress
  rehearsal: SIGTERM after two stages, saved at 1,064,564, a new empty machine put back the
  checkpoint and the stages and resumed at 1,064,564, stopped at the marker. Part 2, to the end
  with `DELETE_WHEN_FINISHED`: the trainer finished, the supervisor uploaded every stage file,
  stages.jsonl and log.jsonl, and only then ran the delete; state done, no power-off.
- `cloud/dry_run/launch-vlm.txt`, `launch-c.txt` (32 vCPUs) and `launch-vlm-64.txt`,
  `launch-c-64.txt` (64 vCPUs, amendment 2): `launch --dry-run` of the four settings examples
  (placeholder names, a stand-in gcloud): the lines step 5 expects.
- `cloud/dry_run/equivalence.json`: this branch's trainer and the pinned training build (c4d6f3c)
  on one thread (deterministic): the same checkpoint byte for byte, the same strategy.
- `cloud/dry_run/relay.json`: a real 933 MB stage file through the relay (encrypted, 48.4 MB,
  about 2 minutes) and back, sha256 identical; the k10 tables went through GitHub and back the
  same way (branch `claude/s1b-route-l-prep-k10`, plain).
- `tools/s1b_bp2/tests/test_fc_cloud.py`: the configs, the settings, the relay (and its
  refusals) and `cloud/accept.py`.
- After these, `tools/cloud/vm/startup.sh` changed for Route L's review (M3, 5349eb8), on one
  path only: a Python trainer's next machine also fetches the engine source and Rust. This
  launch's trainer is a plain binary (no `TRAINER_PYTHON_MODULE`), so its machines run the same
  commands as before; `tools/cloud/tests/test_startup.py` covers both paths.

## Rules

- Never write the project, bucket or service account's names into the repo, the PR or a
  message; they live in `~/.config/pokerscribe/`. Never raise `BUDGET_USD`.
- Never download a strategy file or checkpoint to the Mac: the relay reads the bucket as a stream.
- Every `tools.cloud` command writes `--settings` out in full.
- Stop and tell Kevin (and the manager, in #261) at any stop rule below; the containers' arms are
  the fallback, so a stop costs time, not the check.

## Steps on Kevin's Mac

**0. Decisions and the quota.** Kevin approves the caps, $4.80 for Vlm and $3.20 for C (the
same on every path). Then the quota, one line (it prints no names):
```
cd ~/pokerscribe && C=~/.config/pokerscribe/cloud.env && { grep -qE '^PROJECT=.+' "$C" 2>/dev/null || C=~/.config/pokerscribe/cloud-phase8-calibration.env; } && gcloud compute project-info describe --project "$(sed -n 's/^PROJECT=//p' "$C")" --format=json | python3 -c 'import json, sys; q = [x for x in json.load(sys.stdin)["quotas"] if x["metric"] == "CPUS_ALL_REGIONS"][0]; f = q["limit"] - q["usage"]; print("CPUS_ALL_REGIONS limit %d, used %d, free %d: %s" % (q["limit"], q["usage"], f, "path P" if f >= 128 else "path S (or P32)" if f >= 64 else "wait: under 64 free"))'
```
It names the path: P with at least 128 free, S with 64 to 127 (P32 only if the manager or Kevin
chose it over S), and under 64 free nothing launches (find what runs, `leftovers` in step 4).
Write the path down. Kevin gives today's Spot price of the path's machine in us-central1 if he
has one (else $1.445888 for the c4a-highcpu-64 and $0.722944 for the c4a-highcpu-32 stay).

**1. The checkout.** Minutes. This PR's branch, without changing `main`:
```
cd ~/pokerscribe && git status --short && git fetch -q origin claude/s1b-route-l-prep && git checkout -q --detach FETCH_HEAD && git log -1 --format='%h %s'
cd ~/pokerscribe && git diff --numstat 51b921f HEAD -- engine/Cargo.toml engine/Cargo.lock engine/crates/abstract_game engine/crates/abstraction engine/crates/arena engine/crates/blueprint engine/crates/cfr engine/crates/eval engine/crates/format engine/crates/lbr engine/crates/nlhe && echo "trainer code as checked"
cd ~/pokerscribe && shasum -a 256 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/vlm.json docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/c.json && python3 -c 'import json; a = json.load(open("docs/research/runs/s1b/blueprint2/route_l/free_check/plan.json"))["amendments"][0]["training"]["configs"]; print(a["Vlm"]["sha256"], a["C"]["sha256"])'
cd ~/pokerscribe && python3 -c 'import lzma, hashlib, secrets; print("python ok")' && printf x | openssl pkeyutl -encrypt -pubin -inkey docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/relay_pub.pem | wc -c && printf x | RELAY_KEY=test openssl enc -aes-256-cbc -md sha256 -salt -pass env:RELAY_KEY | wc -c
```
The first prints nothing before the commit line (no local changes); the second exactly
`0	6	engine/crates/abstract_game/Cargo.toml`, `0	6	engine/crates/blueprint/Cargo.toml`,
`136	0	engine/crates/blueprint/examples/p10b_scale.rs` and `trainer code as checked` (#265,
merged into this branch on 15 Dec, removed the unused `bp2-contracts` feature from those two
files, six lines each, which no source file names, and added an example that `cargo build --bin
blueprint` doesn't compile: the trainer's code is 51b921f's, as amendment 1 says); the third two sha256s and the same two again; the fourth `python ok`, `384` and `32`.
Anything else: stop and ask Kevin. (If `python3` lacks lzma, use `.venv/bin/python` for the
relay below.) Stay on this checkout until step 8 is done; then `git checkout main`.

**2. The settings files.** Minutes. For each arm, if its file is missing: copy the path's
example (`cloud-s1b-bp2-fc-ARM-64.env.example` on S and P, `cloud-s1b-bp2-fc-ARM.env.example` on
P32), then fill only its empty `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from
`~/.config/pokerscribe/cloud.env` (or, if that has none, the calibration's file, where Mark 3's
bucket is), never printing the values. The commands below are S's and P's (`X=-64`); **on P32
write `X=` instead of `X=-64`** in both. A file there from another path: move it aside first.
```
cd ~/pokerscribe && X=-64 && C=~/.config/pokerscribe/cloud.env && { grep -qE '^BUCKET=.+' "$C" 2>/dev/null || C=~/.config/pokerscribe/cloud-phase8-calibration.env; } && for a in vlm c; do F=~/.config/pokerscribe/cloud-s1b-bp2-fc-$a.env; test ! -e "$F" && cp docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/cloud-s1b-bp2-fc-$a$X.env.example "$F" && python3 - "$F" "$C" <<'EOF'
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
done
```
It prints `filled 3` twice (`filled 2` is right if the source names no service account). Put
today's Spot price, if Kevin gave one, in both files' `SPOT_PRICE_PER_HOUR`. Then, without
printing values:
```
cd ~/pokerscribe && for a in vlm c; do F=~/.config/pokerscribe/cloud-s1b-bp2-fc-$a.env; grep -cE '^(PROJECT|BUCKET)=.+' $F; grep -E '^(BUDGET_USD|RUN_NAME|MACHINE_TYPE)=' $F | tr '\n' ' '; echo; done
cd ~/pokerscribe && X=-64 && for a in vlm c; do F=~/.config/pokerscribe/cloud-s1b-bp2-fc-$a.env; K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)='; diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/cloud-s1b-bp2-fc-$a$X.env.example) && echo "$a same"; done
```
The first must print `2`, then `RUN_NAME=s1b-bp2-fc-vlm MACHINE_TYPE=c4a-highcpu-64
BUDGET_USD=4.80` (P32: `c4a-highcpu-32`), then `2` and the same for `c` with `BUDGET_USD=3.20`;
the second `vlm same` and `c same`. Anything else: stop and ask Kevin.

**3. The k10 tables.** Seconds. The launch uploads `~/abstraction/k10` to both machines:
```
cd ~/pokerscribe && ls -l ~/abstraction/k10 && shasum -a 256 ~/abstraction/k10/*.abs
```
It must list `flop.abs` 1287792 bytes, `turn.abs` 13961780, `river.abs` 123158234, with sha256s
`222620ba...2c2565`, `3e4caf69...74e333` and `db7e6243...8ce36` (plan.json's `k10_sha256`).
Other files there are uploaded too (harmless; `build_log.jsonl` is). **If the folder is missing
or a sha256 differs** (about 140 MB of free disk needed), fetch them from the relay branch:
```
cd ~/pokerscribe && mkdir -p ~/abstraction && test ! -e ~/abstraction/k10 && python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/relay.py receive --branch claude/s1b-route-l-prep-k10 --out ~/abstraction/k10
```
(If a differing folder is there, move it aside first: `mv ~/abstraction/k10 ~/abstraction/k10-old`.)
It prints three lines with those sha256s; then run the first command again.

**4. Quota and leftovers.** Seconds.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env leftovers`:
  write down every machine and its type. Either run's machine there: stop and ask Kevin (it was
  launched already). Any machine of more than 8 vCPUs (A0's included): stop; the launch waits.
- For each arm, `check` must end with "all checks passed":
  ```
  cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env check
  cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env check
  ```
  The quota lines must show `CPUS_ALL_REGIONS: U used of L` with L - U at least the path's
  need (S and P32: 64; P: 128, so L at least 136) and "has room for 64 vCPUs" (P32: 32); the C4A
  line "has room for 64 vCPUs" (P32: 32) with at least the path's need free (or "is N, room for
  ... if no other C4A machine runs (usage not read)" with N at least that need and no C4A machine
  in the leftovers). Less: stop; the launch waits. The machine-type line must read
  "c4a-highcpu-64 exists in us-central1-a (64 vCPUs, 128 GB)" (P32: "c4a-highcpu-32 ... (32
  vCPUs, 64 GB)").
- **The machines may delete themselves** (`DELETE_WHEN_FINISHED`): their service account needs
  the right to delete instances, or a finished machine only powers off and its disk bills
  (about $0.065 an hour, $47 a month) until `cleanup`. Its roles, without printing names:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env && P=$(sed -n 's/^PROJECT=//p' $F) && S=$(sed -n 's/^SERVICE_ACCOUNT=//p' $F) && { [ -n "$S" ] || S="$(gcloud projects describe "$P" --format='value(projectNumber)')-compute@developer.gserviceaccount.com"; } && gcloud projects get-iam-policy "$P" --flatten=bindings --filter="bindings.members:serviceAccount:$S" --format='value(bindings.role)' | grep -xE 'roles/(owner|editor|compute\.admin|compute\.instanceAdmin(\.v1)?)' || echo "NO DELETE ROLE"
  ```
  It must print a role (`roles/editor`, say). `NO DELETE ROLE`: tell Kevin; the launch can still
  go ahead, and step 9's `leftovers` then finds the powered-off machines, which `cleanup --yes`
  deletes.

**5. The launches' dry runs.** Seconds each:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env launch --dry-run
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env launch --dry-run
```
Each must show (as `cloud/dry_run/launch-*-64.txt`, on P32 `launch-*.txt`): "bundle ... (build
mode, 145 MB): config/vlm.json (`config/c.json`), engine-src.tar.gz, run.json, supervisor.py, 4 trainer file(s)
under files/" (3 if k10 has no build_log.jsonl); a machine `ps-s1b-bp2-fc-vlm` (`-c`),
the path's machine type, `SPOT`, with `--instance-termination-action=DELETE`, `--boot-disk-size=100GB`,
`--boot-disk-type=hyperdisk-balanced`, `--boot-disk-auto-delete`, `--scopes=storage-rw,compute-rw`,
`--boot-disk-provisioned-iops=4000` and `--boot-disk-provisioned-throughput=1000`; on S and P
`c4a-highcpu-64`, "price $1.5133/h (machine $1.4459, IP $0.0025, disk $0.0649)" (another machine
price with today's Spot price), "cap $4.80 buys about 3.2 h" (C: "$3.20 buys about 2.1 h") and
"GCE deletes it after 3h10m18s of running" (C: 2h6m52s), about that; on P32 `c4a-highcpu-32`,
"price $0.7904/h (machine $0.7229, ...)", "cap $4.80 buys about 6.1 h" (C: "about 4.0 h") and
"after 6h4m23s" (C: 4h2m55s). Neither may say the machine exists, the run is done or it has cost
anything already. Otherwise stop and ask Kevin.

**6. Launch.** Tell Kevin first, by path:
- S: "The free check's training, one machine at a time: Vlm about 1.6 hours and $2.4, then C
  about 1.1 hours and $1.7, capped at $4.80 and $3.20."
- P: "The free check's training: two machines at once, Vlm about 1.6 hours and $2.4, C about 1.1
  hours and $1.7, capped at $4.80 and $3.20."
- P32: "The free check's training: two machines at once, Vlm about 2.8 hours and $2.2, C about
  1.8 hours and $1.4, capped at $4.80 and $3.20."

Then the launches: **on S only the first line now** (Vlm; C at step 6b); on P and P32 both.
```
cd ~/pokerscribe && mkdir -p ~/s1b-bp2 && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env launch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env launch
```
Then ask Kevin to open a Terminal window for each launched arm (on S, Vlm's now and C's at step
6b), keep the Mac on power and awake, and run its line there (it makes a new machine after a
Spot stop, from the last checkpoint, and ends when the run is done):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env recover 2>&1 | tee -a ~/s1b-bp2/recover-fc-vlm.log
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env recover 2>&1 | tee -a ~/s1b-bp2/recover-fc-c.log
```
If a launch fails (no Spot capacity in any zone, quota), stop and tell Kevin; nothing else is
tried.

**6b. Path S: C after Vlm.** When Vlm's `watch` (step 7) shows state `done` and
`leftovers` lists no machine of more than 8 vCPUs (Vlm's deleted itself), C's check again, then
its launch and its `recover` window (step 6's C lines):
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env leftovers
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env check
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env launch
```
The check must end with "all checks passed" and its quota lines have room for 64 (step 4).
Vlm's files can go to the container (step 8) while C trains. If Vlm failed or stopped before
1,024M, C isn't launched: tell Kevin and the manager (amendment 1: both arms from one source).

**7. Watch.** About every 30 minutes, for each arm:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env watch
```
Stop rules (each arm on its own):
- **The cap can't reach the end.** From the first stage on (16M), work out the hours the cap
  has left, (cap minus cost so far) / the price an hour (1.51 on 64 vCPUs, 0.79 on 32), and the
  hours the run needs, (1,024M minus the
  iterations done) / the speed `watch` shows / 3,600. If the first isn't at least the second
  plus 20 minutes, the cap would end the run with no 1,024M file: run `stop` for that arm, then
  `cleanup --yes`, and tell Kevin and the manager (the containers' arms are the fallback).
  ```
  cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env stop
  ```
- **Failed, or stopped for its budget**, before 1,024M: tell Kevin and the manager; nothing is
  relaunched without Kevin.
- **Memory**: `watch` showing the trainer over 50 GB: tell the manager (it needs about 10).
- A Spot stop needs nothing: `recover` makes a new machine and the run goes on from its last
  checkpoint (at most 15 minutes lost).

**8. On finish: the stage files to the container.** When `watch` shows an arm's state `done`
(the machine then deletes itself), send its files. About 5 minutes an arm (two 933 MB reads,
compressed on the Mac, about 150 MB pushed); one arm at a time:
```
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env) && R="gs://$B/runs/s1b-bp2-fc-vlm/artifacts" && python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/relay.py send --branch claude/s1b-route-l-prep-files-vlm Vlm-16000000.bps=$R/strategy-16000000.bps Vlm-1024000000.bps=$R/strategy-1024000000.bps Vlm-stages.jsonl=$R/stages.jsonl
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-bp2-fc-c.env) && R="gs://$B/runs/s1b-bp2-fc-c/artifacts" && python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/relay.py send --branch claude/s1b-route-l-prep-files-c C-16000000.bps=$R/strategy-16000000.bps C-1024000000.bps=$R/strategy-1024000000.bps C-stages.jsonl=$R/stages.jsonl
```
Each prints one line a file (bytes 933046184 or so, its sha256, `"checked_against_bucket":
["size", "md5"]` or `["size"]`) and a last line `"pushed": ...` with `"encrypted": true`.
Write the lines down for the report. A failure (`gcloud`, a size that differs from the bucket's,
the push refused): stop and tell the manager; nothing was pushed, so it can run again. Then
`git checkout main`.

**9. Clean-up.** When both arms are done and sent:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-fc-vlm.env leftovers
```
It must list neither run's machine (each deleted itself; if one is there, run `cleanup --yes`
with its settings). The buckets' run folders stay until the readings are logged (they are the
originals; about $0.03 a day); the container says in #261 when they can go.

**Report** (to the manager, for #261): the path (S, P or P32) with step 0's quota line, the
commit of step 1, steps 1 to 5's output (no names),
the launch times, each arm's final `watch` (state, iterations, hours, cost), the relay lines of
step 8, and step 9's leftovers.

## In the container (this session), when a files branch arrives

For each arm (`vlm` and Vlm shown; `c` and C the same):
```
cd ~/pokerscribe   # /home/user/pokerscribe here
python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/relay.py receive --branch claude/s1b-route-l-prep-files-vlm --key /root/fc/relay/relay.key --out /root/fc-cloud/got-Vlm | tee /root/fc-cloud/receive-Vlm.log
python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/accept.py --run Vlm --got /root/fc-cloud/got-Vlm --receive-log /root/fc-cloud/receive-Vlm.log
git push origin --delete claude/s1b-route-l-prep-files-vlm
```
`accept.py` checks each file (the relay's sha256, the header's iterations, the pinned spec with
the machine's tables and 32 or 64 threads, the same as the other arm's (amendment 2), the k10
checksums, stages.jsonl) and writes
`results/cloud/Vlm/train.jsonl`. When both arms are accepted, the sha256s are recorded in #261,
this container's Vlm training is stopped and the runner's C can stop; then
```
F=docs/research/runs/s1b/blueprint2/route_l/free_check
mkdir -p /opt/pscloud/bundle/files && ln -sfn /root/abstraction/k10 /opt/pscloud/bundle/files/k10
for d in bin pe v; do ln -sfn /root/fc/$d /root/fc-cloud/$d; done
git fetch origin claude/s1b-route-l-prep
git worktree add --detach /root/fc-tools 60fd112
git -C /root/fc-tools checkout origin/claude/s1b-route-l-prep -- $F/readings.sh $F/plan.json
ONLY="i ii iii iv vi" FC=/root/fc-cloud REC=$PWD/$F/results/cloud bash /root/fc-tools/$F/readings.sh
```
The readings run from a worktree at 60fd112, the newest commit whose tools are `plan.json`'s:
Route L's reader changed after it for the review (`../README.md`, "The checkout the readings
run from"), and the pre-registration stays as it is; `readings.sh` and `plan.json` come from
this branch (amendment 3: the item filter `ONLY`, and its pin). With a second container (below)
this one runs every item but (v); without one, leave `ONLY` out and it runs all six.
If either arm fails or is refused, both arms are read from the containers instead
(amendment 1, "both arms from one source").

### Two containers (amendment 3): item (v) on a second $0 container

Item (v) (the leaf tables, S at the seven tables, the searcher's counts) is about half of the
readings and needs only Vlm's 1,024M file, the reading build and the k10 tables; every step
already keeps a container's 4 cores busy, so a second container is what cuts the wall time
(about 4 hours instead of 8 to 12). The manager starts it: a $0 session on this repository's
environment, at branch `claude/s1b-route-l-prep`, told to do "The second container" below.

Here, once Vlm is accepted and the second container's key branch is there:
```
python3 $F/cloud/relay.py receive --branch claude/s1b-route-l-prep-key-v --out /root/fc-cloud/key-v
python3 $F/cloud/relay.py send --branch claude/s1b-route-l-prep-files-v --public-key /root/fc-cloud/key-v/relay_pub.pem Vlm-1024000000.bps=/root/fc-cloud/runs/Vlm/strategy-1024000000.bps search=/root/fc/v/bin/search pokerscribe_engine.abi3.so=/root/fc/v/pe/pokerscribe_engine.abi3.so
```
A session can delete only the branches it pushed (the git proxy refuses the others), so each
side deletes its own once the other has what it carries: the second container deletes the key
branch once the files branch is there, this one deletes the files branch once the results branch
is there, and the results branch (plain results, no strategy file) is left for the manager's
clean-up.
When its results branch is there (and this container's part has finished):
```
python3 $F/cloud/relay.py receive --branch claude/s1b-route-l-prep-readings-v --out /root/fc-cloud/readings-v
mkdir -p /root/fc-cloud/readings-v/x && tar -C /root/fc-cloud/readings-v/x -xzf /root/fc-cloud/readings-v/readings-v.tgz
R=/root/fc-tools/$F/results/readings
(cd /root/fc-cloud/readings-v/x/readings && for f in leaf* S-*; do [ -e "$R/$f" ] || cp "$f" "$R/"; done)
cat /root/fc-cloud/readings-v/x/readings/steps.jsonl >> "$R/steps.jsonl"
FC=/root/fc-cloud REC=$PWD/$F/results/cloud bash /root/fc-tools/$F/readings.sh
cp -r /root/fc-tools/$F/results/readings $F/results/
git push origin --delete claude/s1b-route-l-prep-files-v
```
The last `readings.sh`, all six items, plays nothing when every result is there and logs
"readings done" for the six. If one of the second container's results is missing it plays that
step here; remove `leaf.json` too if an S table is missing (the leaf file stays over there).
Then `summarize.py` reads them once. Rehearsed on 15 Dec with the dry run's stand-ins: both
halves at once here (32 steps and 9, every exit 0), put together as above, the last pass
played nothing, and `summarize.py` read the 41 steps; every result the same as the one-container
dry run's but BR6's values and the leaf file's bytes (both built on 4 threads, which depends on
timing; the leaf summary and S's results are the same).

**After amendment 4** (16 Dec; `plan.json`): the second container fetches the branch, checks
out `readings.sh` and `plan.json` into its worktree again
(`git fetch origin claude/s1b-route-l-prep && git -C /root/fc-tools checkout origin/claude/s1b-route-l-prep -- $F/readings.sh $F/plan.json`)
and runs the same `ONLY=v` command. It keeps the leaf tables, plays S at mixed again (saved
without `mcache=32`; the first result is renamed `S-mixed.before-amendment4.*`), then the five
other tables and S's counts, about 5.5 hours, and sends its results as before but to a new
branch, `claude/s1b-route-l-prep-readings-v2` (`relay.py` refuses a branch that exists;
`claude/s1b-route-l-prep-readings-v` keeps the stopped results as the record of the stop). Here
the merge above reads `readings-v2` in place of `readings-v`. If its leaf file
or relay key is gone, this container builds the leaf tables again from the plan's seed and plays
all of item (v) itself (`ONLY=v` here, where none of its results are yet).

**The second container**, at branch `claude/s1b-route-l-prep`, in its checkout:
```
F=docs/research/runs/s1b/blueprint2/route_l/free_check
python3 -m pip install treys    # compare.py's one package beyond the standard library
mkdir -p /root/fc/relay /root/fc-v/runs/Vlm /root/fc-v/v/bin /root/fc-v/v/pe /root/abstraction
python3 $F/cloud/relay.py new-key --key /root/fc/relay/relay.key --public-key /root/fc/relay/relay_pub.pem
python3 $F/cloud/relay.py send --plain --branch claude/s1b-route-l-prep-key-v relay_pub.pem=/root/fc/relay/relay_pub.pem
python3 $F/cloud/relay.py receive --branch claude/s1b-route-l-prep-k10 --out /root/abstraction/k10
mkdir -p /opt/pscloud/bundle/files && ln -sfn /root/abstraction/k10 /opt/pscloud/bundle/files/k10
```
Then wait for `claude/s1b-route-l-prep-files-v` (`git ls-remote origin claude/s1b-route-l-prep-files-v`
every few minutes) and `git pull` (for `results/cloud/Vlm/train.jsonl`, Vlm's accepted sha256):
```
python3 $F/cloud/relay.py receive --branch claude/s1b-route-l-prep-files-v --key /root/fc/relay/relay.key --out /root/fc-v/got
mv /root/fc-v/got/Vlm-1024000000.bps /root/fc-v/runs/Vlm/strategy-1024000000.bps
install -m 755 /root/fc-v/got/search /root/fc-v/v/bin/search
mv /root/fc-v/got/pokerscribe_engine.abi3.so /root/fc-v/v/pe/
git push origin --delete claude/s1b-route-l-prep-key-v
git worktree add --detach /root/fc-tools 60fd112
git -C /root/fc-tools checkout origin/claude/s1b-route-l-prep -- $F/readings.sh $F/plan.json
ONLY=v FC=/root/fc-v REC=$PWD/$F/results/cloud bash /root/fc-tools/$F/readings.sh
tar -C /root/fc-tools/$F/results -czf /root/fc-v/readings-v.tgz readings
python3 $F/cloud/relay.py send --plain --branch claude/s1b-route-l-prep-readings-v readings-v.tgz=/root/fc-v/readings-v.tgz
```
Keep a background keepalive while `readings.sh` runs (about 4 hours), and run it again after a
container restart (the finished steps are kept). `readings.sh` checks Vlm's file against
`results/cloud/Vlm/train.jsonl`, the build against `plan.json` and the tables against their
checksums, and stops on any difference; after a stop or a failed step the results are sent all
the same (`steps.jsonl` records it) and the stop is reported in #261 as it is, never worked
around. If the container was replaced (the private key under `/root/fc/relay` gone), the files
branch can't be read: say so, and the files are sent again to a new key. The second container judges nothing: it pushes only its public key
and its results (no strategy file, no private key), and `summarize.py` runs here, once.

### On the runner, if both arms come from its container

The runner (branch `claude/s1b-route-l-fc-c`) finished C at 1,024M (21:21 UTC, 15 Dec) and
trains Vlm next in the same container (`runner_c/`, started 22:07 UTC), so both arms come from
the containers (amendment 1, one source). Vlm runs about 10,000 iterations a second on 4
threads (this container's 64M to 128M stage: 6,380 s), so it reaches 1,024M about 28 hours
after its start, about 02:00 UTC on 17 Dec, restarts aside. The cloud files stay the first
choice if they arrive first. Then, in the runner's checkout:
```
F=docs/research/runs/s1b/blueprint2/route_l/free_check
python3 -m pip install treys xxhash    # compare.py's and the coverage tools' two packages
git fetch origin claude/s1b-route-l-prep
git worktree add --detach /root/fc-tools 60fd112
git -C /root/fc-tools checkout origin/claude/s1b-route-l-prep -- $F/readings.sh $F/plan.json
mkdir -p /root/fc/v/bin /root/fc/v/pe /root/fc-rec
python3 /root/fc-tools/$F/cloud/relay.py receive --branch claude/s1b-route-l-prep-builds-v --out /root/fc/got-v
install -m 755 /root/fc/got-v/search /root/fc/v/bin/search
cp /root/fc/got-v/pokerscribe_engine.abi3.so /root/fc/v/pe/
ln -sfn $PWD/$F/results/C /root/fc-rec/C
ln -sfn $PWD/$F/runner_c/results/Vlm /root/fc-rec/Vlm
FC=/root/fc REC=/root/fc-rec bash /root/fc-tools/$F/readings.sh
```
- The training build is the runner's own (`results/C/setup.json`: blueprint, lbr6 and the
  bindings at `plan.json`'s sha256s), and so are the k10 tables (`/root/abstraction/k10`, the
  path the files' headers name). `readings.sh` looks for them in `/root/fc/bin` and as
  `/root/fc/pe/pokerscribe_engine.abi3.so`; copy any kept elsewhere there first.
- The reading build (search and its bindings, `plan.json`'s `binaries.reading`) is on
  `claude/s1b-route-l-prep-builds-v` (pushed 15 Dec, plain: builds of public code; received
  back here with both sha256s right). Delete the branch once the readings have used it.
- `REC` puts the two arms' records side by side: C's in `results/C/`, Vlm's in
  `runner_c/results/Vlm/`. `readings.sh` checks the four stage files against them, the builds
  against `plan.json` and the tables against their checksums, and stops on any difference.
- About 7 hours at the lab runs' rates (README: 10 to 12); keep a keepalive and run it again
  after a restart (the finished steps are kept). Then commit `results/readings` (small files)
  on the runner's branch, and `summarize.py` reads them once.
- **Split with this container** (amendment 3, about 4 hours): the runner runs
  `ONLY="i ii iii iv vi"` and sends Vlm's 1,024M file here, encrypted to this container's key
  (`relay.py`'s default, `cloud/relay_pub.pem`):
  `python3 /root/fc-tools/$F/cloud/relay.py send --branch claude/s1b-route-l-fc-c-files-v Vlm-1024000000.bps=/root/fc/runs/Vlm/strategy-1024000000.bps`;
  this container receives it with its private key and runs `ONLY=v` with `REC` holding the
  runner's Vlm records, then sends its results back as "Two containers" above.
