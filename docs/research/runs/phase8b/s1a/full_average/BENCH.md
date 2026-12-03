# The k200 speed bench of the dense layout with the full average (prepared 2 Dec 2026)

Prepared for Manager Fred, not launched. Kevin approved the bench at a $1 cap on 2 Dec 2026
(`experiments.md`, "Kevin's decisions after the S1a free check", item 1); the launch is the
manager's to schedule. Everything paid in it is in the launch brief below the line, which Kevin
pastes into a Claude Code session on his Mac; it asks him to confirm the cap again.

## What and why

With the full average everywhere, the dense layout trains the index's own algorithm: the same
run bit for bit on one thread, the same file byte for byte (`declared.md`, condition (a)). What
changes is speed and memory, and at k200 the memory goes the wrong way. The arrays cover the
whole tree (35.46 GB for `six-lean` at 100 big blinds with k200, `blueprint size`), while the
index holds only the sets play meets. Mark 3's index run met 184M of the 1,385M information
sets by 4,096M iterations and was resident at 11.65 GB, with a peak of 32.6 GB at an export.
So speed is the layout's only gain, and only a measurement at k200 tells how much there is.
At k10 the lab run measured 25,240 iterations a second on 4 threads against the index's 16,200
and 15,706 (I and A), 1.56 and 1.61 times as fast (`RESULT.md` in this folder).

The bench trains Mark 3's spec with `"dense": {}` (`bench_k200.json`: `runs/phase8/trainer.json`,
nothing else changed) to 64M iterations on Mark 3's machine type, a c4a-highcpu-64 Spot machine
on 64 threads with huge pages. It uses the cloud trainer, as a real run would, with Mark 3's
stages at 16M, 32M and 64M. Every chunk of training then matches a line of Mark 3's
calibration log (`runs/phase8/results/calibration/log.jsonl`), and each stage matches one of its
stages (`stages.jsonl`).

## The reference: Mark 3's calibration, the same segments

| Segment | Seconds | Iterations a second | Resident at the end | Save | Stage: export seconds, peak, change |
| --- | ---: | ---: | ---: | ---: | --- |
| 0 to 1M | 10.6 | 113,138 | 2.08 GB | 1.7 s | |
| 1M to 16M | 66.3 | 239,847 | 3.48 GB | 3.8 s | 8.8 s, 17.01 GB, none |
| 16M to 32M | 71.5 | 241,831 | 5.55 GB | 5.3 s | 8.6 s, 25.27 GB, 0.1399 |
| 32M to 64M | 129.9 | 259,323 | 5.99 GB | 6.5 s | 8.8 s, 25.95 GB, 0.1232 |

From 1M to 64M: 267.7 s, 235,000 iterations a second.

## What is read, and what is expected

Reported, not judged. No decision follows from it on its own: the manager reads it for Kevin,
for the choice of layout for S1b's training (speed against memory).

- **Speed**: the iterations a second of each segment, against the table above. The headline
  figure is 1M to 64M.
- **Memory**: the resident memory at each line and the peak at each stage's export.
  - The model (`blueprint size`): 35.46 GB of arrays, resident early under huge pages,
    whatever play reaches (at k10 every 2 MiB page was written within about a million
    iterations).
  - Base: 2.08 GB, Mark 3's resident memory less its arrays and index at the end.
  - So the resident memory in training should be at most about 37.5 GB.
  - An export adds the file (5.88 GB) and the weights (8 bytes an information set, 11.08 GB),
    so the peak should be at most about 54.5 GB.
  - The margin on the 128 GB machine is then at least 73.5 GB.
- **Checkpoints**: 35.29 GB each, the whole arrays (`dense_checkpoint_file`). Four saves, at
  1M, 16M, 32M and 64M, each with its seconds in the progress line. At the disk's 1,000 MiB/s,
  about 35 s. The Spot warning gives 30 s without the 2-minute notice, so a save may not fit
  (`runs/phase8b/s1a/NO_WORSE.md`, "The 30-second warning"); the bench measures it. The
  upload's time to the bucket is `watch`'s checkpoint line.
- **The change at 32M and 64M**: near Mark 3's (0.1399, 0.1232), since it is the same
  algorithm. A sanity check, not a test: runs on 64 threads are not repeatable to the bit.
- **Not measured**: the speed after pruning starts (140M) and in the later stages, where the
  index's own speed rose to 463,534 a second. The bench stops at 64M to stay under $1.

## Cost

At the settings' prices (`cloud-bench.env.example`): the machine and its IP $1.448 an hour; the
disk (200 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s) $0.076 an hour while it exists.

| Part | Minutes | Basis |
| --- | ---: | --- |
| Boot, the Rust build, the bucket tables | about 15 | Phase 8's calibration |
| Training to 64M | up to about 5 | Mark 3's 4.6 minutes, if the dense layout is not slower |
| Four saves of 35.3 GB and three exports | about 3 | 35 s a save at 1,000 MiB/s, 9 s an export |
| The last checkpoint's upload, power off | about 2 to 4 | 35.3 GB to the bucket in the region |
| **Machine** | **about 27** | **about $0.65** |
| Disk, until `cleanup` (about 45 minutes) | | about $0.06 |

About $0.71 in all; the cap, $1, leaves about $0.29. With `BUDGET_MARGIN_MINUTES=5` the
supervisor stops the trainer at about $0.87, about 34 minutes of running. Google's
`--max-run-duration` stops the machine at the cap, about 39 minutes. If the cap stops the run
before 64M, the progress lines up to the stop are still the reading: a stop ends the chunk with
its own line. The checkpoint in the bucket costs about $0.70 a month, so the brief deletes the
run's folder once the logs are down, after Kevin says yes.

## Checked here ($0)

- `cloud-bench.env.example`, with placeholder names and a $1 budget, passes the settings'
  own checks (`Settings.problems`): disk needed 189.16 GB of 200, the trainer's 55 GB inside
  the machine's 128 GB with 10% spare.
- A dress rehearsal with the cloud tools' own `local-test` (2 Dec 2026, this container, 4
  threads, this PR's `blueprint`): `bench_k200.json` with `until` 16M and stages from 1M,
  the k10 tables standing in for k200 at the same path. It passed in 6.8 minutes:
  - Google's stop (SIGTERM) at the 2M stage: the trainer saved at iteration 2,108,565 in 5.3 s
    and exited 75 (the save took 4.8 s);
  - a new machine with an empty disk got the 1.92 GB checkpoint back and resumed at 2,108,565
    after 9.0 s;
  - stages at 1M, 2M, 4M and 8M, the first after the resume read against the 2M file;
  - the stop marker: saved at 8,073,289, stopped 6.9 s after it;
  - the trainer's peak 3.31 GB.

---

You are launching and watching a short benchmark on a rented machine (about 30 minutes, capped
at $1), then reporting its result. A 64-core machine trains the six-max `six-lean` blueprint on
the dense memory layout for 64M iterations and measures its speed and memory. It plays only
against itself: nothing talks to any poker site. The plan is
`docs/research/runs/phase8b/s1a/full_average/BENCH.md`, above this brief; read only what a
step below needs.

**Rules, for the whole session**
- Every shell command starts with `cd ~/pokerscribe && `. Shell variables don't carry over
  between your commands, so set the ones a command needs in that command.
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is $1 and only Kevin sets it (step 2). Never raise `BUDGET_USD`. Never `resume` or
  relaunch after the cap stops the run.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine, disk or bucket folder.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: the rented machine builds the Rust engine from this
checkout's `engine/`, so the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && git status --short
cd ~/pokerscribe && ls docs/research/runs/phase8b/s1a/full_average/bench_k200.json docs/research/runs/phase8b/s1a/full_average/cloud-bench.env.example
cd ~/pokerscribe && grep -c 'dropped on 2 Dec 2026' engine/crates/blueprint/src/spec.rs
```
`git status --short` must print nothing, both files must be listed, and the count must be 1 or
more. Anything else: stop and ask Kevin (the PR isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-s1a-bench.env` and `--settings "$S"`. Write the `--settings`
flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words.
- If `~/.config/pokerscribe/cloud-s1a-bench.env` is missing: copy
  `docs/research/runs/phase8b/s1a/full_average/cloud-bench.env.example` there, then fill only
  its empty `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from
  `~/.config/pokerscribe/cloud-phase8-calibration.env` (Phase 8's) with a small script that
  never prints the values and never edits that file. If it exists, don't overwrite it.
- Ask Kevin: "Do you approve a cap of $1 for S1a's k200 speed bench (BENCH.md: about 30
  minutes, about $0.71 expected)?" Only on his yes, set `BUDGET_USD=1` in the file. No yes:
  stop here.
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1a-bench.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep -x 'BUDGET_USD=1' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1a-bench.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)=' && diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase8b/s1a/full_average/cloud-bench.env.example) && echo same
  ```
  The first prints 3 and the line `BUDGET_USD=1`; the second prints `same`. Anything else: stop
  and ask Kevin.
- The bucket tables (Phase 6's, 138 MB): `cd ~/pokerscribe && ls -l ~/abstraction/k200`. If the
  folder is missing or empty, stop and ask Kevin.
- The run's folder in the bucket must be empty (names not printed):
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1a-bench.env && B=$(sed -n 's/^BUCKET=//p' $F) && gcloud storage ls "gs://$B/runs/s1a-dense-bench-1/" 2>/dev/null | wc -l
  ```
  It must print 0. Not 0: stop and ask Kevin.
- `cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" leftovers`:
  only the bucket may be listed. Anything else (a machine or disk, a static IP, a snapshot, an
  image): write it down without its name and ask Kevin whether it is a live run he knows
  about. Go on only if he says so, and only if no other 64-core machine is running (the quota
  may hold one).
- `cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" check`
  must end with "all checks passed", and its C4A CPU quota line for us-central1 must have room
  for 64 vCPUs. Less, or the quota not read: stop and ask Kevin.
- `cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" launch --dry-run`
  must show c4a-highcpu-64, SPOT, a 200 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s,
  a build-mode bundle with `bench_k200.json` and the k200 tables, about $1.52 an hour, and
  `--max-run-duration` of about 2,360 s (39 minutes, the $1 cap at that price).

**3. Launch.**
```
cd ~/pokerscribe && mkdir -p ~/s1a-bench && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-s1a-bench.env recover 2>&1 | tee -a ~/s1a-bench/recover.log
```

**4. Watch** every 5 minutes: one
`cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" watch`
(no `--every`), the same with `logs -n 5`, and `cd ~/pokerscribe && tail -5 ~/s1a-bench/recover.log`.
Write down the time each step starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 minutes or so: boot, the Rust build, copying the bucket tables;
- **training**, about 10 minutes with the saves: progress lines at 1M, 16M, 32M and 64M
  iterations (each after a save of a 35 GB checkpoint), and `"event":"done"` at 64M. Expected
  speed about 110,000 at the first line, then 200,000 to 400,000 iterations a second; slower is
  not a stop, but write it down;
- memory: the trainer at most about 38 GB in training and 55 GB at the exports (16M, 32M,
  64M), the machine's figure on the same line under 70 GB;
- the checkpoint written and uploaded (`watch`'s checkpoint line, about 35 GB);
- cost rising about $1.52 an hour, near $0.71 at the end.

Stop and ask Kevin if:
- `recover` exits before the run is done (a stop not by a preemption, setup stuck), or the cap
  stops the run;
- no progress line for 20 minutes once the build is done;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears;
- the machine's memory passes 70 GB.

**5. On finish** (`recover.log` ends with "finished: the run is done", or the cap stopped the
run, and `recover` has exited):
```
cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" artifacts --download ~/s1a-bench/run --only '*.jsonl'
cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" logs -n 60 > ~/s1a-bench/trainer-log.txt
cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" watch > ~/s1a-bench/final-watch.txt
cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" cleanup --yes
cd ~/pokerscribe && python -m tools.cloud --settings "$HOME/.config/pokerscribe/cloud-s1a-bench.env" leftovers
```
Check `~/s1a-bench/trainer-log.txt` and `final-watch.txt` for any project, bucket or account
name and replace each with `<project>`, `<bucket>` or `<account>`. Then ask Kevin: "The bench's
folder in the bucket holds its 35 GB checkpoint (about $0.70 a month). Delete that folder?"
Only on his yes:
```
cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1a-bench.env && B=$(sed -n 's/^BUCKET=//p' $F) && gcloud storage rm -r "gs://$B/runs/s1a-dense-bench-1/" > /dev/null && echo deleted
```
Touch nothing else in the bucket.

**6. Report.** Write `~/s1a-bench/report.md` with:
- `~/s1a-bench/run/log.jsonl` and `~/s1a-bench/run/stages.jsonl`, verbatim;
- the trainer's lines with `"iterations"` and the `"event":"done"` line from
  `trainer-log.txt`, verbatim (names replaced);
- the final cost line and the checkpoint line of `final-watch.txt`;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above, and
  whether the run's folder was deleted;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each step started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/s1a-bench`.
