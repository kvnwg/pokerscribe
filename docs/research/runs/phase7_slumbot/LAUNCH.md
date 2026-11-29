# Phase 7 Slumbot launch briefs

Two briefs for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`, one run at a
time. Kevin pastes everything below a brief's line as one message:

1. **Brief 1, the checks run** (about 15 to 17 hours, capped at $26).
2. **Brief 2, the Slumbot run** (about 74 hours, capped at $35): only after the manager session
   has read Brief 1's report and says go.

The runbook is `README.md` in this folder; where the two differ, the brief wins (it never
raises a cap). Kevin approved both caps on 29 Nov 2026.

## Brief 1: the checks run

---

You are launching and watching the Phase 7 checks run (cloud, about 15 to 17 hours, capped at
$26), then reporting its result. The runbook is
`docs/research/runs/phase7_slumbot/README.md`, "The runs, step by step"; read only what a step
below needs. Nothing in this run talks to Slumbot.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- Never raise `BUDGET_USD` (26). Never `resume` or relaunch after the cap stops the run.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here.
- Don't commit or push. Don't launch the Slumbot run: that is Brief 2. Rule 4 holds: no
  automated play on live sites, nothing on a platform that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud`, the job and the reader are
standard-library Python, and the rented machine builds the Rust engine from this checkout's
`engine/`, so the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
python3 -c "import json; d='docs/research/runs/phase7_slumbot/'; c=json.load(open(d+'checks.json')); s=json.load(open(d+'pr60_slots.json')); print('ok' if c['layout']==s['layout'] and c['f16']==s['f16'] and c['preflop'] else 'NOT FILLED')"
grep -c 'shared-randomness' engine/crates/search/src/bin/search.rs    # 1 or more: PR #60 is in
```
`NOT FILLED` or a 0: stop and ask Kevin (PR #60 or #61 isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase7-checks.env` and `--settings "$S"` (a separate file,
so Phase 7's `cloud-phase7.env` stays as it is). Write the `--settings` flag out each time: zsh
doesn't split `P="--settings ..."; cmd $P` into two words, so that form fails. Shell variables
don't carry over between your commands, so set `S` in each one.
- If `~/.config/pokerscribe/cloud-phase7-checks.env` is missing: copy
  `docs/research/runs/phase7_slumbot/cloud-checks.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase7.env` with a
  small script that never prints the values and never edits `cloud-phase7.env`. If it exists,
  don't overwrite it.
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase7-checks.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=26' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase7_slumbot/cloud-checks.env.example) && echo same
  ```
  Anything else: stop and ask Kevin.
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- The files the job takes from the Mac:
  ```
  ls -l ~/phase6/run1/strategy-512000000.bps
  ls ~/abstraction/k200
  ls docs/research/runs/phase7/results/match-01.json docs/research/runs/phase7/results/bench.json docs/research/runs/phase7/results/pilot.json
  ```
  If one is missing, stop and ask Kevin.
- What the job reuses from Phase 7's run in the bucket (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase7-checks.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/hu-phase7-512m/artifacts/" | grep -cE '/part-[0-9]+\.leafpart$'                       # 34
  gcloud storage ls "gs://$B/runs/hu-phase7-512m/artifacts/" | grep -cE '/lbr-search-(fcpa14|b56_14)-([1-9]|10)\.deals$'  # 20
  ```
  Not 34 parts: stop and ask Kevin (the job would refuse). Fewer than 20 LBR files is not a
  stop: the job plays LBR for the missing ones itself (up to 1.3 hours); write the count in
  the report.
- `python -m tools.cloud --settings "$S" leftovers`: only the bucket may be listed. A machine,
  disk, IP, snapshot or image: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed".
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highcpu-64, SPOT, a
  160 GB disk and `--max-run-duration` of about 63,200 s (17 h 33 min, the $26 cap at about
  $1.48 an hour).

**3. Launch.**
```
mkdir -p ~/phase7s
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase7-checks.env recover 2>&1 | tee -a ~/phase7s/checks-recover.log
```

**4. Watch** every 30 to 60 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`) and
`tail -5 ~/phase7s/checks-recover.log`. Healthy:
- machine RUNNING; trainer running, crashes 0; progress reported in the last few minutes;
- progress moves through the plan, in this order: the leaf table put together from the 34
  reused parts (none built); the reproduction (2,000 deals); the layout check's bench and
  pilot; the preflop tables (about 3 hours); the preflop chunk; `preflop-lbr`, 20 runs, then
  `preflop-repeat`, 20 runs (only if the first passed); `decision`; then f16: its bench, its
  pilot, `f16-size` (the deals it chose), the `f16` chunks, the `f16-repeat` chunks (only after
  a pass), `f16-lbr`, 20 runs, and one chunk against the blueprint;
- memory: the trainer under 70 GB of 128 (about 52 GB in the f16 matches);
- artifacts growing, no failed uploads;
- cost rising about $1.48 an hour;
- a restart after a preemption is normal (at most 10).

Write down `f16-size`'s deals when it appears. The $26 holds Part B in full only up to 8,000
deals; above that, the cap is expected to stop the run during the f16 chunks, the repeat or
`f16-lbr`. That is foreseen and not a stop: `decision.json` is already written. Don't raise
the cap. Go to step 5 when the run has stopped.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops it before `decision`;
- progress isn't reported for 30 minutes (the preflop tables report as they build);
- a crash, a repeated failed upload, an error or a WARNING appears;
- memory passes 70 GB.

If the run ends with "the reproduction failed" or "the layout check failed", that is by the
plan: no other check runs and no Slumbot match may be played. Go to step 5.

**5. On finish** (`checks-recover.log` ends with "finished: the run is done", or the cap
stopped the run after `decision`, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase7s/checks --only '*.json'
python3 docs/research/runs/phase7_slumbot/slumbot_gate.py --checks ~/phase7s/checks; echo "slumbot_gate.py exit $?"
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # only the bucket
```
Keep the bucket as it is: the Slumbot run reuses this run's `decision.json` and preflop table
parts from it.

**6. Report.** Write `~/phase7s/checks-report.md` with:
- the reader's output and `~/phase7s/checks/summary.md`, verbatim, and its exit code;
- from `~/phase7s/checks/decision.json`: `reproduced`, `slumbot_agent`, and whether the layout,
  preflop and f16 checks passed (f16: "not finished" if the cap stopped it);
- the final cost line, and `f16-size`'s deals;
- the count of Phase 7's LBR files found in step 2, and any "plays LBR against L" line in the
  log;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided);
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there). Don't start Brief 2.

---

## Brief 2: the Slumbot run

---

You are launching and watching the Phase 7 Slumbot run (cloud, about 74 hours, three days,
capped at $35), then reporting its result. The rented machine plays 2,000 pilot hands and then
40,000 hands against slumbot.com's public API, at most one request a second, with no login.
The runbook is `docs/research/runs/phase7_slumbot/README.md`, "The runs, step by step"; read
only what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- Never raise `BUDGET_USD` (35). Never `resume` or relaunch after the cap stops the run.
- Never send a request to slumbot.com from the Mac, and never read, print or copy the machine's
  API token (`slumbot.token`, on its disk only). Only the job on the machine plays.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here.
- Don't commit or push. Rule 4 holds: Slumbot's API is offered for testing bots, and nothing
  else is played anywhere.

**0. Two go-aheads from Kevin.** Ask him, and wait for both:
- the manager session has read the checks run's report and says go;
- he has settled his own step: whether to write to Eric Jackson, Slumbot's author, before a run
  of about 160,000 requests over three days.

Without both, stop here.

**1. Pull** and check the checks run's decision:
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
python3 -c "import json; d=json.load(open('$HOME/phase7s/checks/decision.json')); print('ok', d['slumbot_agent']) if d.get('reproduced') is True and d.get('slumbot_agent') else print('NO MATCH')"
```
`NO MATCH`: stop and ask Kevin (the job would refuse to play anyway).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase7-slumbot.env` and `--settings "$S"`. Write the
`--settings` flag out each time (zsh doesn't split `P="--settings ..."; cmd $P`, so that form
fails), and set `S` in each command.
- If `~/.config/pokerscribe/cloud-phase7-slumbot.env` is missing: copy
  `docs/research/runs/phase7_slumbot/cloud-slumbot.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase7.env` with a
  small script that never prints the values and never edits that file. If it exists, don't
  overwrite it.
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase7-slumbot.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=35' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase7_slumbot/cloud-slumbot.env.example) && echo same
  ```
  Anything else: stop and ask Kevin.
- Ask Kevin for today's Spot price of c4a-highmem-8 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has about $0.28 from 27 Nov 2026; keep it if he has none).
- `ls -l ~/phase6/run1/strategy-512000000.bps` and `ls ~/abstraction/k200`. If either is
  missing, stop and ask Kevin.
- What the job reuses from the bucket (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase7-slumbot.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/hu-phase7-512m/artifacts/" | grep -cE '/part-[0-9]+\.leafpart$'           # 34
  gcloud storage ls "gs://$B/runs/hu-phase7-checks/artifacts/" | grep -c '/decision\.json$'                  # 1
  gcloud storage ls "gs://$B/runs/hu-phase7-checks/artifacts/" | grep -cE '/preflop-part-[0-9]+\.leafpart$'  # 1 or more
  ```
  Anything else: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only the bucket may be listed (the checks
  run's machine must be gone). Anything else: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed".
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highmem-8, SPOT, a
  120 GB disk and `--max-run-duration` of about 406,600 s (112 h 56 min, the $35 cap at about
  $0.31 an hour).

**3. Launch.**
```
mkdir -p ~/phase7s
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake for the three
days, and run there:
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase7-slumbot.env recover 2>&1 | tee -a ~/phase7s/slumbot-recover.log
```

**4. Watch** every 1 to 2 hours, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`) and
`tail -5 ~/phase7s/slumbot-recover.log`. Healthy:
- machine RUNNING; trainer running, crashes 0; progress reported in the last 30 minutes;
- hands rising out of 42,000: the pilot's 2,000 (about 3.5 hours), its chosen luck measure,
  then the match's 40,000;
- about 6.3 s a hand on average (the cap covers up to 9.6 s);
- memory: the trainer under 40 GB of 64;
- cost rising about $0.31 an hour, near $23 at the end, under the $35 cap;
- a restart after a preemption is normal (at most 10), and so is a hand now and then given up
  after an API error (the job notes it).

Stop and ask Kevin if:
- the job reports itself paused (Slumbot didn't answer for 2 hours: `paused.json`). Once Kevin
  sees the site answering again in his browser, and only on his word,
  `python -m tools.cloud --settings "$S" launch --force` goes on from the hands done;
- `recover` exits before the run is done, or the run ends `refused` (three hands in a row
  failed, or the token was refused more than 3 times);
- progress isn't reported for 30 minutes outside a pause;
- a crash, a repeated failed upload, an error or a WARNING appears;
- memory passes 40 GB, the average passes 9.6 s a hand, or the cost will pass $35 before the
  end. An unfinished match is not judged.

**5. On finish** (`slumbot-recover.log` ends with "finished: the run is done" and `recover`
has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase7s/slumbot --only '*.json*'
python3 docs/research/runs/phase7_slumbot/slumbot_gate.py --checks ~/phase7s/checks --slumbot ~/phase7s/slumbot; echo "slumbot_gate.py exit $?"
grep -c '"token"' ~/phase7s/slumbot/*.jsonl | grep -v ':0$'     # must print nothing
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # only the bucket
```
If the `grep` prints a file, stop and ask Kevin before anything leaves the Mac.

**6. Report.** Write `~/phase7s/slumbot-report.md` with:
- the reader's output and `~/phase7s/slumbot/summary.md`, verbatim, and its exit code;
- the pilot's chosen measure, and the match's bb/100, SE and z on it (the bar: pass if z is
  above -2.5);
- the final cost line;
- the hands given up, the pauses and the token resets, with their UTC times;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided);
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there).

---
