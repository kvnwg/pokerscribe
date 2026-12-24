# Launch: the exam's own trial (cap $4)

A fresh session has reviewed `PLAN.md` (`REVIEW.md`), and its findings are answered there. Run from the
owner's Mac, in order, by the owner or by a session with that Mac attached. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the
same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a
file you write or the repo. Tool output will show them (steps 3 to 6 and 8 do); write `<project>`, `<bucket>`,
`<account>`.

**1. The code.** It must end with `sources match`.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/exam/trial/prepare.py sources
```

If it says `SOURCES DIFFER`, the engine or the exam's tools have changed on `main` since `trial.json` was
written. Check with `git log` that the changes are meant to be in it, write the config again
(`python3 -m tools.exam.make_config trial`), and merge that through a pull request before going on.

**2. The settings.** Copies the account lines of an earlier run's settings into this run's file,
outside the repo. It must print `ready`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/trial/prepare.py settings
```

**3. The files in the bucket.** It must print five lines: `strategy-1024000000.bps 5881958696`,
`strategy-2048000000.bps 5881958696`, `strategy-4096000000.bps 5881958700`,
`route-l-4096000000.bps 14664264888`, and `s1b-bp2-stage-s4096.json` with a small size.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-exam-trial.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" "gs://$B/runs/six-lean-1/artifacts/strategy-2048000000.bps" "gs://$B/runs/six-lean-1/artifacts/strategy-4096000000.bps" "gs://$B/runs/s1b-bp2-route-l/artifacts/route-l-4096000000.bps" "gs://$B/runs/s1b-bp2-route-l/artifacts/s1b-bp2-stage-s4096.json" | awk '/gs:/ {n = split($NF, p, "/"); print p[n], $1}'
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must
show `c4a-highcpu-64`, Spot, and a $4.00 budget. If today's Spot price is above
`SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env launch --dry-run
```

**5. Launch.** This step spends the money. A session runs it in the background, never under a
10-minute limit. (A launch cut off before `created` made no machine and can simply be run again.)

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-trial && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env recover 2>&1 | tee -a ~/exam-trial/recover.log
```

**7. The result.** Prints the scorecards, and at the end whether everything is as the plan says it must be. It
works during the run too: it then says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env artifacts --download ~/exam-trial/results --only 'exam-*.json' && python3 docs/research/runs/exam/trial/prepare.py result ~/exam-trial/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-trial.env leftovers
```

**9. Keep the small files.** The stranger and the small file stay in the bucket, with the run's artifacts. This
puts their sha256s in the repo, so that every later exam asks for these same files. Merge it through a pull request.

```bash
cd ~/pokerscribe && mkdir -p docs/research/runs/exam/trial/results && cp ~/exam-trial/results/exam-prepared.json docs/research/runs/exam/trial/results/
```

## If something isn't as it must be

- **"The known reading didn't repeat".** The job has played no table and cost about 15 minutes. Don't launch
  again: the engine plays differently from the one that made the old reading.
- **Only `m2048`, `r4` or `l4096` is wrong: the second look** (cap $2, about 50 minutes and $1.25). After step 9, with
  that file's name instead of `r4`:

  ```bash
  cd ~/pokerscribe && python3 -m tools.exam.make_config second r4 docs/research/runs/exam/trial/second.json && python3 docs/research/runs/exam/trial/prepare.py settings second
  ```

  Merge `second.json` through a pull request, then steps 4 to 8 with `cloud-exam-second.env`, a folder of its own
  (`~/exam-second`), and `prepare.py result ~/exam-second/results second`. If the same thing is wrong again, the
  figures go to the owner.
- **BR6 didn't refuse `cut`: BR6 trains longer.** The same, with 2,400M iterations (cap $2) and, if that isn't
  enough, 7,000M (`br6-long`, cap $3):

  ```bash
  cd ~/pokerscribe && python3 -m tools.exam.make_config br6 2400000000 docs/research/runs/exam/trial/br6.json && python3 docs/research/runs/exam/trial/prepare.py settings br6
  ```

  `prepare.py result DIR br6` says whether `cut` is refused now. The exam says at the same time that its other checks are
  missing: that is so, only BR6 ran. The length that works goes into `make_config.py` (`strong`, `br6`).
- **Anything else**: the failed row is looked at first, and nothing is launched again before the owner knows.

The manager adds the ledger lines (`python3 -m tools.exam.read --config
docs/research/runs/exam/trial/trial.json --ledger docs/research/exam_ledger.csv ~/exam-trial/results`), the
result and the actual cost to `docs/research/experiments.md` and `MANAGER.md`, "Spend".
