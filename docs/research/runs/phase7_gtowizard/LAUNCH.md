# Phase 7 GTO Wizard Benchmark launch brief

One brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It comes after the checks run (its `decision.json`
is in `../phase7_slumbot/results/checks/`) and needs nothing from the Slumbot match. It may
start once the Slumbot match has ended: both runs live in Phase 7's bucket, so run them one
after the other.

The runbook is `README.md` in this folder; where the two differ, the brief wins (it never raises
a cap). The cap is proposed, not approved: Kevin sets it in step 4.

---

You are helping Kevin with the Phase 7 GTO Wizard Benchmark: first his own small harness run on
this Mac (22 hands with `checkcall`), then a cloud run of 20,000 hands of the agent the checks
chose (about 42 hours on one c4a-highmem-8 Spot machine, over two UTC days; cap proposed at
$20), then a report. The rented machine plays GTO Wizard AI through the Benchmark API; GTO
Wizard scores it with its own AIVAT. The runbook is
`docs/research/runs/phase7_gtowizard/README.md`; read only what a step below needs.

**Rules, for the whole session**
- **The API key never passes through you.** Never ask Kevin to paste it, never read, print,
  copy or pipe it, never run a command that does. Every command that touches it (it reads the
  Keychain inline) is one Kevin runs in his own Terminal window; he tells you how it went, and
  you read the files it wrote, which hold no key.
- Never write a project, bucket, service account, billing account, email or bot name in a
  reply, a file you write or the repo. Tool output will show them; write `<project>`,
  `<bucket>`, `<account>`, `<bot>`.
- **These hands are an exam, never data.** Don't use them, the log or the score to choose,
  train, tune or calibrate anything, and don't suggest it (`tools/gtowizard/README.md`, "THE
  TERMS"). The run plays `decision.json`'s agent and nothing else.
- Never raise `BUDGET_USD`, and never set it or `TRAINER_ARGS` without Kevin's word (step 4).
  Never `resume`, `launch --force` or relaunch without his word.
- Never run `python -m tools.gtowizard play` (or anything else with the key) on the Mac while
  the machine runs: one key, one session at a time.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here.
- Don't commit or push. Rule 4 holds: the Benchmark API is offered for evaluating bots, under
  GTO Wizard's terms, and nothing else is played anywhere.

**0. Go-aheads.** Ask Kevin, and wait for all five:
- the manager session says go;
- GTO Wizard has granted the API key, and it is in his Keychain as `gtowizard-benchmark`
  (`tools/gtowizard/README.md`, "Getting access");
- the bot name is settled (public and permanent; every hand below counts under it, the harness
  hands too);
- he has read GTO Wizard's terms (https://benchmark.gtowizard.com/terms/) and accepts them;
- whether he approves the $20 cap (he may set another; you never propose a higher one).

Without all five, stop here.

**1. Pull** and check the checks run's decision:
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
python3 -c "import json; d=json.load(open('docs/research/runs/phase7_slumbot/results/checks/decision.json')); print('ok', ' '.join(d['slumbot_agent'])) if d.get('reproduced') is True and d.get('slumbot_agent') else print('NO AGENT')"
```
`NO AGENT`: stop and ask Kevin (the job would refuse to play anyway). Write the agent's
options in the report.

**2. Kevin's harness run, on this Mac, in his own Terminal.** No agent and no cloud: the
`checkcall` bot only, to see the real API before the machine plays it ("The first real run" in
`tools/gtowizard/README.md`). Ask him to run each block in his own Terminal window, in
`~/pokerscribe`, and to tell you what it printed (he may paste output: it holds no key). You
run nothing with the key.

a. The key and the caps (four small requests, no hand):
   ```
   GTOWIZARD_API_KEY="$(security find-generic-password -a "$USER" -s gtowizard-benchmark -w)" .venv/bin/python -m tools.gtowizard limits
   ```
   It must show the caps (10,000 a day, 25,000 a week, 50,000 a month) and what is used. A
   refused key or an error: stop.
b. Two hands, one in each seat:
   ```
   mkdir -p ~/phase7g
   GTOWIZARD_API_KEY="$(security find-generic-password -a "$USER" -s gtowizard-benchmark -w)" .venv/bin/python -m tools.gtowizard play --hands 2 --log ~/phase7g/harness.jsonl --bot checkcall --accept-terms
   ```
   It must exit 0.
c. You, with no request: `.venv/bin/python -m tools.gtowizard stats ~/phase7g/harness.jsonl`.
   Both result checks must say `ok` (or `unchecked` if GTO Wizard AI's cards aren't shown).
d. You: read `~/phase7g/harness.jsonl`. Look for `note` lines, and for `notes`, `fallback` and
   `postflop_first` on the hands; compare `game_state` with the table in
   `tools/gtowizard/README.md`, "What isn't known yet", and write down every difference.
   **If there is a `betting_order` note, or `postflop_first` says the small blind acts first
   after the flop, stop here** and tell Kevin to send that to the manager session: it is a
   different game from the one the blueprint plays, and the cloud job would refuse it anyway.
   A `fallback`, a `mismatch` or a `lost` line: stop and ask Kevin.
e. Kevin runs (a) again. The server's count must have grown by 2. If not, write that in the
   report (the server's count can't be relied on, and the job's ledger carries the caps alone);
   it is not a stop.
f. Twenty hands in all, the same log:
   ```
   GTOWIZARD_API_KEY="$(security find-generic-password -a "$USER" -s gtowizard-benchmark -w)" .venv/bin/python -m tools.gtowizard play --hands 20 --log ~/phase7g/harness.jsonl --bot checkcall --accept-terms --resume
   ```
   Then (c) and (d) again over the whole log, with the same stops. Keep the log and its
   `.results.json` for the report.

**3. The key into Secret Manager, by Kevin in his own Terminal.** The machine reads it from
there at every start, into an owner-only file in memory outside the run's folder; it never goes
into the repo, the bundle, the settings, the metadata, a log or an artifact (`README.md` in
this folder, "The key"). Ask Kevin to run, in his own Terminal (the values are read from his
settings file and not printed):
```
F=~/.config/pokerscribe/cloud-phase7.env; P=$(sed -n 's/^PROJECT=//p' $F); A=$(sed -n 's/^SERVICE_ACCOUNT=//p' $F)
gcloud services enable secretmanager.googleapis.com --project "$P"
security find-generic-password -a "$USER" -s gtowizard-benchmark -w | tr -d '\n' | gcloud secrets create gtowizard-benchmark --project "$P" --replication-policy=automatic --data-file=-
gcloud secrets add-iam-policy-binding gtowizard-benchmark --project "$P" --member="serviceAccount:$A" --role=roles/secretmanager.secretAccessor >/dev/null && echo bound
```
He tells you whether each worked. If `gtowizard-benchmark` already exists, it is not replaced
here: ask him whether it holds the key in his Keychain today.

**4. The settings file.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase7-gtowizard.env` and `--settings "$S"`. Write the
`--settings` flag out each time (zsh doesn't split `P="--settings ..."; cmd $P`, so that form
fails), and set `S` in each command.
- If `~/.config/pokerscribe/cloud-phase7-gtowizard.env` is missing: copy
  `docs/research/runs/phase7_gtowizard/cloud-gtowizard.env.example` there, then fill only its
  empty `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase7.env`
  with a small script that never prints the values and never edits that file. If it exists,
  don't overwrite it.
- Set `BUDGET_USD` to the cap Kevin approved in step 0, and `TRAINER_ARGS=--accept-terms`
  because he accepted the terms there. Nothing else.
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase7-gtowizard.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -E '^BUDGET_USD=' $F                               # the cap Kevin approved
  grep -x 'TRAINER_ARGS=--accept-terms' $F                # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD|TRAINER_ARGS)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase7_gtowizard/cloud-gtowizard.env.example) && echo same
  ```
  Anything else: stop and ask Kevin.
- Ask Kevin for today's Spot price of c4a-highmem-8 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has about $0.28 from 27 Nov 2026; keep it if he has none).

**5. Checks before launch.**
- `ls -l ~/phase6/run1/strategy-512000000.bps` and `ls ~/abstraction/k200`. If either is
  missing, stop and ask Kevin.
- What the job reuses from the bucket (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase7-gtowizard.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/hu-phase7-512m/artifacts/" | grep -cE '/part-[0-9]+\.leafpart$'   # 34
  gcloud storage ls "gs://$B/runs/hu-phase7-checks/artifacts/" | grep -c '/decision\.json$'          # 1
  gcloud storage ls "gs://$B/runs/" | grep -c '/hu-phase7-gtowizard/$'                               # 0
  ```
  Anything else: stop and ask Kevin (a `1` on the last line means an earlier attempt; Kevin
  decides whether it goes on with `launch --force` or not at all).
- `python -m tools.cloud --settings "$S" leftovers`: only the bucket may be listed (the Slumbot
  run's machine must be gone). Anything else: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed", with the
  lines "secretmanager.googleapis.com is enabled" and "secret gtowizard-benchmark has an
  enabled latest version in Secret Manager".
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highmem-8, SPOT, a
  120 GB disk, `--scopes=cloud-platform` and `--max-run-duration` of about 232,300 s
  (64 h 32 min, the $20 cap at about $0.31 an hour; another cap scales it). Make sure no line of
  its output holds the key: it can't (the machine reads Secret Manager), but look.

**6. Launch.**
```
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake for the two
days, and run there:
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase7-gtowizard.env recover 2>&1 | tee -a ~/phase7g/recover.log
```

**7. Watch** every 1 to 2 hours, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`) and
`tail -5 ~/phase7g/recover.log`. Healthy:
- machine RUNNING; trainer running, crashes 0; progress reported in the last 30 minutes;
- hands rising out of 20,000, about 6.3 s a hand on average (the cap covers about 10 s);
- after 10,000 hands in a UTC day, "waiting for a cap" (the day's) until midnight UTC, up to
  about 6.5 hours, then hands rising again. That is by the plan, not a stop;
- memory: the trainer under 40 GB of 64;
- cost rising about $0.31 an hour, near $13 at the end;
- a restart after a preemption is normal (at most 10).

Stop and ask Kevin if:
- the job reports itself paused (a progress line with `"event": "paused"`; the run ends
  before 20,000 hands, and `paused.json` holds the reason). Its `reason` says why: `cap` (a week's or month's cap: something else used the key),
  `rate_limited` (a 429), `fallback` (a hand the bot couldn't play, finished by rule; tell the
  manager session), `problems` (lost hands in a row), `key_refused`, or `outage` (no answer for
  2 hours). Only on his word, and after the cause is settled,
  `python -m tools.cloud --settings "$S" launch --force` goes on from the hands done;
- the run ends `refused` (`end.json`; the small blind acting first after the flop, or no
  decision);
- `recover` exits before the run is done;
- progress isn't reported for 30 minutes outside a cap wait;
- a crash, a repeated failed upload, an error or a WARNING appears ("refused to upload ...: it
  holds a secret" above all: write its file name, never its content);
- memory passes 40 GB, the average passes 10 s a hand, or the cost will pass the cap before the
  end. An unfinished run is reported as unfinished, not judged.

**8. On finish** (`recover.log` ends with "finished: the run is done", `recover` has exited, and
`watch` shows 20,000 hands and no pause):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase7g/run --only '*.json*'
python -m tools.cloud --settings "$S" watch                 # the final cost line
```
Then ask Kevin to run, in his own Terminal (it prints file names only, and must print nothing):
```
security find-generic-password -a "$USER" -s gtowizard-benchmark -w | tr -d '\n' | grep -rlF -f - ~/phase7g
```
If it prints a file, stop: nothing leaves the Mac, and Kevin decides what next. Otherwise:
```
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # only the bucket
```
The secret stays in Secret Manager unless Kevin asks to delete it (a few cents a month).

**9. Report.** Write `~/phase7g/gtowizard-report.md` with:
- from `~/phase7g/run/gtowizard-result.json`: `hands`, the AIVAT figure (`aivat`:
  `bb_per_100`, `se`, `ci95`, and `by_seat`), the raw bb/100, and the server's own figures
  (`server.this_run` with `matches_logs`, and `server.all_time`), plus `fallbacks`, `lost`,
  `resumed`, `unanswered_new_hands` and `bot_fixes`;
- from `~/phase7g/run/gtowizard-agent.json`: `agent_args` (they must be `decision.json`'s
  from step 1);
- the harness run: what `stats` said, the differences from the README's table, and whether the
  server's count grew by 2;
- the final cost line, the cap waits with their UTC times, and every pause with its reason;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided);
- the launch and end times, and `git rev-parse --short HEAD`.

No bar is applied and nothing is decided by the score: write the figures and leave the
reading to Kevin. Check the file for any project, bucket, account, email or bot name and for
the key's absence (Kevin's `grep` from step 8 over `~/phase7g` again), then tell Kevin it is
ready to send to the manager session (or to paste its text back there). The hand logs stay on
the Mac, out of the repo.

---
