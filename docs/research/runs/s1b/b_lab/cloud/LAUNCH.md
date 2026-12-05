# (b)'s judged runs, one cloud job: launch brief

The commands Kevin runs on his Mac, in `~/pokerscribe`, to launch, watch, download and clean up
the run in `CLOUD.md`. They can also be pasted as one message to a local Claude Code session
there (everything below the line). **Only once Manager Fred has sent the launch message**: it
holds the key to the files (step 2).
Every command starts with `cd ~/pokerscribe && `, so each one works on its own in a new
Terminal window. Each is followed by what it should print.

The plan is `CLOUD.md` in this folder, and the job is `tools/s1b_b/job.py` (its docstring has
every step). Where they differ from this brief, the brief wins (it never raises a cap).

**This is the fourth launch: the 188 shards left, with the fix.** The third
(`s1b-b-lab-n-3`, c4a-highmem-64) passed the equivalence and was stopped by its cap after 60 of
its 252 shards: every shard's flop solves ran on a rayon pool of 64 threads, 62 pools on 64
cores, so each shard took about 1.7 times its CPU (CLOUD.md, "The third launch"). The fix, in
the job's config (`job-4.json`, `env`): `RAYON_NUM_THREADS=1` and `MALLOC_ARENA_MAX=2` for every
command; the worker checked in its container that results stay the same to the bit (CLOUD.md,
"The fourth launch"). What changes for Kevin: step 0 only puts the third run's settings aside
(its machine and disk are deleted already); step 1 checks out the launch commit bea7a95 (on
the branch `claude/s1b-b-launch-4`, 06f1a3e plus the fix); step 3 makes the settings anew from
main's example (the run `s1b-b-lab-n-4`, c4a-standard-64 with 256 GB, the config `job-4.json`,
the cap 3 hours at today's price, at most $10); the files (step 2) are the same; the results go
to `~/s1b-b-4/`. **Launch only after this brief's PR is merged** (steps 1 and 3 compare with
main).

---

You are launching and watching S1b.0 (b)'s judged runs on lab_n (cloud, capped at 3 hours of
the machine), then
downloading their results. A rented 64-core machine builds the engine from this checkout, checks
that it reproduces four of the container's results to every digit, then plays the 188 shards
the first three launches and the worker's container left: LBR6-wide-T against the lab
blueprint's searcher, the blueprint and its searcher in the arena, and the searcher against the
blueprint at seven bot tables. The programs play only each other: nothing talks to
any poker site.

| | |
| --- | --- |
| Settings | `~/.config/pokerscribe/cloud-s1b-b.env` |
| Example | `docs/research/runs/s1b/b_lab/cloud/cloud-s1b-b.env.example` |
| Run (machine `ps-<run>`) | `s1b-b-lab-n-4` on c4a-standard-64, config `job-4.json` (the third, `s1b-b-lab-n-3`, is closed already) |
| Launch commit | bea7a95134244fb14c1a09513a14a1dd7b76f09d (branch `claude/s1b-b-launch-4`) |
| Cap (`BUDGET_USD`) | 3 hours at today's price, at most $10.00 (step 3 works it out): $5.33 at the worker's estimate of $1.777 an hour. With the first three launches' $9.43, (b)'s cloud total is at most $14.76, within the $19.43 Kevin approved on 5 Dec |
| Central estimate | 1.9 hours, about $3.40 (1.6 to 2.2 hours) |
| Files | `~/pokerscribe-s1b-b/lab_n/` (lab_n.bps, lab_n.bps.leaf: 616 MB) and `~/pokerscribe-s1b-b/k10/` (three tables, 138 MB) |
| The job's progress | one step a shard: 0 to 188 |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is Kevin's. Never raise `BUDGET_USD`. Never `resume` or relaunch after the cap stops
  the run: what is left is finished in the worker's container at $0.
- Nothing is run again: a result is never measured again with more hands or other seeds.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine or any other run's folder in the bucket.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**0. The third run's settings.** Its machine and disk are deleted (Kevin, 5 Dec); its bucket
folder stays as it is. Put its settings aside (step 3 makes new ones):
```
cd ~/pokerscribe && grep '^RUN_NAME=' ~/.config/pokerscribe/cloud-s1b-b.env && mv -n ~/.config/pokerscribe/cloud-s1b-b.env ~/.config/pokerscribe/cloud-s1b-b-lab-n-3.env && ls ~/.config/pokerscribe/ | grep -c '^cloud-s1b-b'
```
It prints `RUN_NAME=s1b-b-lab-n-3`, then `2` (the second and third runs' settings, put aside).
Another run name, or `recover` still running in a Terminal window: stop and ask Kevin.

**1. The checkout.** Nothing is built on the Mac: the machine builds `search` and the bindings
from this checkout's `engine/`, which must be 4add526's (the job refuses another). **Launch from
bea7a95, not main**: it is 06f1a3e (the second and third launches' checkout) plus the fix, on
the branch `claude/s1b-b-launch-4`; main changed `engine/` and two of the comparison's Python
files after 06f1a3e. Stay on it until step 8's cleanup, then `git checkout main`.
```
cd ~/pokerscribe && git fetch -q origin main claude/s1b-b-launch-4 && git checkout -q --detach bea7a95134244fb14c1a09513a14a1dd7b76f09d && git status --short && git rev-parse --short HEAD
cd ~/pokerscribe && ls tools/s1b_b/job.py docs/research/runs/s1b/b_lab/cloud/job-4.json
cd ~/pokerscribe && git diff --quiet 4add526 HEAD -- engine app tools/compare.py tools/hidden.py tools/luck.py tools/simulate.py && git diff --quiet origin/main HEAD -- tools/s1b_b docs/research/runs/s1b/b_lab/cloud/job-4.json && git status --porcelain --untracked-files=all engine app | wc -l
```
The first prints `bea7a95`, the second both files, the third `0`. Otherwise stop and ask Kevin
(the engine has changed since 4add526, the job or its config differ from main's, or `engine/`
or `app/` holds files git doesn't track).

**2. The files.** If `~/pokerscribe-s1b-b/lab_n` and `~/pokerscribe-s1b-b/k10` still hold
the files from the earlier launches, skip to "Then:" below (the check). Otherwise: they come from
the worker's container, encrypted (AES-256) and split into 11
parts under 100 MB, on the temporary branch `s1b-b-lab-n-files` of the repo (deleted once the
run is merged). The key is in the manager's launch message. It never goes to the repo, to a file
or to the shell's history: the second command reads it from the clipboard into a variable of
that one command, clears the clipboard, and unsets the variable when it ends. Copy the key (64
hexadecimal characters) to the clipboard just before the second command, then:
```
cd ~/pokerscribe && mkdir -p ~/pokerscribe-s1b-b/lab_n ~/pokerscribe-s1b-b/k10 ~/pokerscribe-s1b-b/enc && git fetch -q origin s1b-b-lab-n-files && git archive FETCH_HEAD files | tar -x -C ~/pokerscribe-s1b-b/enc && ls ~/pokerscribe-s1b-b/enc/files | wc -l
cd ~/pokerscribe && export S1B_KEY="$(pbpaste)" && pbcopy < /dev/null && printf '%s\n' "$S1B_KEY" | grep -cE '^[0-9a-f]{64}$' && { K=~/pokerscribe-s1b-b && for n in lab_n.bps lab_n.bps.leaf flop.abs turn.abs river.abs; do case $n in lab_n*) d=lab_n ;; *) d=k10 ;; esac; cat $K/enc/files/$n.enc.* | openssl enc -d -aes-256-cbc -md sha256 -pass env:S1B_KEY -out $K/$d/$n 2>/dev/null || echo "FAILED $n"; done; echo decrypted; }; unset S1B_KEY
```
The first prints `11` (about 750 MB to fetch). The second prints `1`, then `decrypted`, and no
FAILED line. If it prints `0`, the clipboard didn't hold the key: copy it again and rerun the
second command.
Then:
```
cd ~/pokerscribe && (cd ~/pokerscribe-s1b-b && shasum -a 256 -c ~/pokerscribe/docs/research/runs/s1b/b_lab/cloud/files.sha256)
cd ~/pokerscribe && ls -A ~/pokerscribe-s1b-b/lab_n ~/pokerscribe-s1b-b/k10
```
The first prints five lines ending in `OK`. The second lists `lab_n.bps` and `lab_n.bps.leaf`,
then `flop.abs`, `river.abs` and `turn.abs`, and nothing else: the bundle takes every file in
those folders (the encrypted parts stay outside them). Otherwise stop and ask Kevin.

**3. Settings.** Every `tools.cloud` command below writes the `--settings` flag out in full: zsh
doesn't split `P="--settings ..."; cmd $P` into two words.
- The settings file is gone (step 0): make it from **main's** example (the checkout's is the
  second launch's), then fill only its empty `PROJECT`, `BUCKET` and
  `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env` (the
  calibration's) with a small script that never prints the values and never edits that file. If
  it exists, don't overwrite it.
  ```
  cd ~/pokerscribe && git fetch -q origin && F=~/.config/pokerscribe/cloud-s1b-b.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && test ! -e "$F" && git show origin/main:docs/research/runs/s1b/b_lab/cloud/cloud-s1b-b.env.example > "$F" && grep -c '^RUN_NAME=s1b-b-lab-n-4$' "$F" && python3 - "$F" "$C" <<'EOF'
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
  It prints `1`, then `filled 3`. Nothing: the file was there already, stop and ask Kevin.
  `0`: main's example isn't the fourth launch's yet (the PR isn't merged): stop.
- Ask Kevin for today's Spot price of **c4a-standard-64** in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has the worker's estimate, $1.71: CLOUD.md, "The fourth
  launch"). If Kevin has none, stop and ask him.
- The cap: 3 hours of the machine at that price, at most $10.00 (the manager, 5 Dec). This reads the launcher's own hourly price (machine, IP and disk)
  from its dry run and writes `BUDGET_USD`:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-b.env && P=$(python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env launch --dry-run 2>&1 | sed -n 's/^price \$\([0-9.]*\)\/h.*/\1/p') && python3 - "$F" "$P" <<'EOF'
  import math, sys
  f, p = sys.argv[1], float(sys.argv[2])
  cap = min(10.00, math.floor(3 * p * 100) / 100)
  out = [f"BUDGET_USD={cap:.2f}\n" if line.startswith("BUDGET_USD=") else line for line in open(f)]
  open(f, "w").writelines(out)
  print(f"price ${p}/h, cap ${cap:.2f}, {cap / p:.2f} h")
  EOF
  ```
  At $1.71 it prints `price $1.7774/h, cap $5.33, 3.00 h`. Write the line down. A cap
  under 2.5 hours (`, 2.4` or less: a price over $4.00 an hour, the $10 limit): stop and tell the
  manager before launching.
- Then, without printing values:
  ```
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-b.env && grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F && grep '^BUDGET_USD=' $F
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-b.env && K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)=' && diff <(grep -vE "$K" $F) <(git show origin/main:docs/research/runs/s1b/b_lab/cloud/cloud-s1b-b.env.example | grep -vE "$K") && echo same
  cd ~/pokerscribe && F=~/.config/pokerscribe/cloud-s1b-b.env && C=~/.config/pokerscribe/cloud-phase8-calibration.env && for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  They print `3` and the `BUDGET_USD` line (the cap just worked out), then `same`, then three
  `same` lines. Anything else: stop and ask Kevin.

**4. Checks before launch.**
- This run's folder in the bucket must be empty (this is its first machine):
  ```
  cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-b.env) && gcloud storage ls "gs://$B/runs/s1b-b-lab-n-4/" 2>/dev/null | wc -l
  ```
  It prints `0`. Otherwise stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env leftovers`:
  write down every machine listed and its type. This run's own machine listed: stop and ask
  Kevin (it was launched already). `ps-s1b-b-lab-n-3` listed: the third machine wasn't
  deleted, stop and ask Kevin. Any machine of more than 8 vCPUs: stop and tell Kevin the run
  waits (the global quota is 72 and this machine needs 64). A static IP, a snapshot or an image:
  stop and ask Kevin.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env check`
  must end with "all checks passed". The quota lines must include
  `quota ... CPUS_ALL_REGIONS: U used of 72` with U at most 8, and "CPUS_ALL_REGIONS has room
  for 64 vCPUs", and a C4A line with room for 64 vCPUs, and for each of the four zones
  "c4a-standard-64 exists in <zone> (64 vCPUs, 256 GB)" and "the trainer's 200 GB fits
  c4a-standard-64's 256 GB in <zone> with 10% to spare". A FIX line on any, or a limit other
  than 72: stop and tell Kevin the run waits.
- `cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env launch --dry-run 2>&1 | grep -v '^would upload'`
  must show:
  - "bundle ... (build mode, 763 MB): config/job-4.json, engine-src.tar.gz,
    python-requirements.txt, run.json, supervisor.py, 211 trainer file(s) under files/" (211 at
    the first three launches);
  - a machine `c4a-standard-64`, `SPOT`, with `boot-disk-size=100GB`, `hyperdisk-balanced`,
    `provisioned-iops=4000` and `provisioned-throughput=1000` in its gcloud line;
  - "price $1.7774/h (machine $1.7100, IP $0.0025, disk $0.0649); cap $5.33 buys about 3.0 h"
    (other figures with today's Spot price, the cap the one step 3 wrote);
  - "GCE stops it after 2h5Xm of running (the budget)": at most 3 hours.

  Otherwise stop and ask Kevin. (The worker ran this dry run in its container with placeholder
  names on 5 Dec, from bea7a95, and got these lines at the estimated price.)
- Tell Kevin before launching, and launch only on his yes: "(b)'s judged runs, fourth launch,
  on c4a-standard-64: the 188 shards left with the fix, about 1.9 hours, about
  $<1.9 x the price>, capped at $<the cap> and 3 hours. With the first three launches'
  $9.43, (b)'s cloud total is at most $<9.43 + the cap>, within the $19.43 you approved. The
  first 30 to 45 minutes end with the equivalence check: if the machine's results differ from
  the container's, it stops there at about $1. If the cap stops the run, the rest runs in the
  worker's container at $0."

**5. Launch.**
```
cd ~/pokerscribe && mkdir -p ~/s1b-b-4 && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env launch
```
It ends with the "Watch it:" lines. Then ask Kevin to open a second Terminal window, keep the Mac
on power and awake, and run there (the recovery loop restarts the machine after a Spot
preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env recover 2>&1 | tee -a ~/s1b-b-4/recover.log
```
Tell the manager the launch time (UTC).

**6. Watch** every 30 minutes, not more often:
```
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env logs -n 5
cd ~/pokerscribe && tail -5 ~/s1b-b-4/recover.log
```
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes: boot, the Rust build of `search`, the 750 MB of files, the
  pinned wheel (treys);
- then the job's lines: `"step":"sources","state":"done"`, the bindings' build (a few
  minutes, `"step":"bindings","state":"done"`), then `"step":"pool"` with the number of shards;
- about 15 to 20 minutes later, `"step":"equivalence","state":"passed"`;
- then the progress rises by one a shard: T's first, a few minutes each, on the cores the
  equivalence's pieces free; then the A shards (about 0.8 hours each) and more T's; then the
  E against S shards after about 1.2 hours of the pool, the last about 1.45;
- memory on `watch`'s line under about 200 GB (about 170 GB at the busiest);
- artifacts growing (`s1b-b-eq-*`, `s1b-b-<shard>.json`, `.done.json`, `s1b-b-summary.json`), no
  failed uploads;
- cost rising about $1.7774 an hour (at the estimated price);
- a restart after a preemption is normal: the job finds its results in the bucket and runs again
  only the shards that were running.

**7. Stop and ask Kevin** if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run (then steps 8 and 9);
- "refused" appears in the logs. The job refuses (exit 2) if the engine source or a Python file
  isn't 4add526's, if a file's sha256 isn't the planned one, if the machine has under 250 GB, if
  the equivalence finds a difference, or if a shard fails twice;
- no new step line for 45 minutes before `"step":"pool"`, no `equivalence ... passed` 40
  minutes after it, or no new progress line for 90 minutes after the first shard is done;
- a crash, a repeated failed upload, an error or a WARNING appears;
- the machine's memory passes 240 GB.

**8. On finish** (`recover.log` ends with "finished: the run is done", or the run stopped
another way, and `recover` has exited). Download with gcloud, never `artifacts --download`:
```
cd ~/pokerscribe && mkdir -p ~/s1b-b-4/results && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-s1b-b.env) && gcloud storage cp --no-clobber "gs://$B/runs/s1b-b-lab-n-4/artifacts/s1b-b-*" ~/s1b-b-4/results/
cd ~/pokerscribe && ls ~/s1b-b-4/results | wc -l && ls ~/s1b-b-4/results/*.done.json | wc -l
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env watch
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env cleanup --yes
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-b.env leftovers
cd ~/pokerscribe && shasum -a 256 ~/s1b-b-4/results/* > ~/s1b-b-4/sha256.txt && wc -l ~/s1b-b-4/sha256.txt
```
The second prints the number of files, then the number of shards done (the number in the
`run` list, 188, if the run is complete). `watch` gives the final cost line; `cleanup` deletes the
machine and its disk and keeps the bucket. Keep the bucket as it is.

**9. If the run didn't finish** (no `"event":"done"`, `s1b-b-summary.json` has
`"complete": false`): don't relaunch. The shards without a `.done.json` run in the worker's
container at $0.

**10. Report.** Write `~/s1b-b-4/report.md` with:
- from `~/s1b-b-4/results/s1b-b-summary.json`: `complete`, `equivalent`, `speed`, `shards` and
  `by_condition`, verbatim;
- from `s1b-b-equivalence.json`: each piece's `same`, `seconds` and `cpu_seconds`;
- from `s1b-b-sources.json`: `bad` (it must be empty);
- the final cost line, and the leftovers after cleanup as
  kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name. Delete the decrypted files' copies
that aren't needed any more: `cd ~/pokerscribe && rm -rf ~/pokerscribe-s1b-b/enc`
(keep `lab_n/` and `k10/` until the manager says the run is merged). Then zip the results:
`cd ~ && zip -q -r s1b-b-4-results.zip s1b-b-4` (a few MB). Tell Kevin the report and the zip are
ready for the manager session: the worker merges the shards with its own. Say that the run
changes nothing: it plays (b)'s registered runs, which are read only once each condition is
merged.
