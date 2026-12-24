# Launch: the first real exam (cap $4)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1**, all merged into main: this folder, the exam's parts 5 and 6, the outside bot's fix (#346) with its number of servers
(`OUTSIDE` in `tools/exam/make_config.py`), and **`../strangers/second/file.json`**. The one command that writes it is in
`../strangers/second/LAUNCH.md` (`prepare.py exam DIR`). Its card tables are in `~/abstraction/k200-second`.

**1. The code.** Nothing may be listed after the pull.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/first/prepare.py settings && python3 docs/research/runs/exam/first/prepare.py sources
```

**3. The files in the bucket.** It must print seven names, each with a size, and no error.

```bash
cd ~/pokerscribe && E=~/.config/pokerscribe/cloud-exam-first.env && B=$(sed -n 's/^BUCKET=//p' $E) && for x in $(sed -n 's/^REUSE_ARTIFACTS=//p' $E | tr ',' ' '); do gcloud storage ls -l "gs://$B/runs/${x%%:*}/artifacts/${x#*:}" | awk '/gs:/ {n = split($NF, p, "/"); print p[n], $1}'; done
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && for x in leftovers check "launch --dry-run"; do python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env $x || break; done
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-first && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env recover 2>&1 | tee -a ~/exam-first/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule. During the run it says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env artifacts --download ~/exam-first/results --only 'exam-*.json' && python3 docs/research/runs/exam/first/prepare.py result ~/exam-first/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container or the Mac. It decides nothing.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-first.json ~/exam-first/results
```

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **`exam-refused.json`**: the outside bot's lock didn't hold. The run never starts it again. Don't launch again.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.

The manager adds the ledger lines (`python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-first.json --ledger
docs/research/exam_ledger.csv ~/exam-first/results`), the result and the real cost to `experiments.md` and `MANAGER.md`, "Spend".
