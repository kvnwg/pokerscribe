# Launch: our full-size files against the outside bot (cap $5)

`PLAN.md` says what it is and how it is read. The manager launches it from the owner's Mac, in this order. Stop
at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the
same time.

**Before step 1:** this pull request is on main, the card tables are in `~/abstraction/k200`, and an
earlier run's settings are in `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**1. The code.** Nothing may be listed after the pull.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings.** Copies the account lines of the earlier run into this run's file, and writes the config with
this checkout's checksums beside it, both outside the repo. It must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/outside_bot/full_size/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/outside_bot/full_size/prepare.py sources
```

**3. Our two files in the bucket.** It must print `strategy-4096000000.bps 5881958700` and
`strategy-1024000000.bps 5881958696`, in either order.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-outside.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-4096000000.bps" "gs://$B/runs/six-lean-1/artifacts/strategy-1024000000.bps" | awk '/gs:/ {n = split($NF, p, "/"); print p[n], $1}'
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-highcpu-64`, Spot, and a $5.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put
today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env launch --dry-run
```

**5. Launch.** This step spends the money. A session runs it in the background, never under a 10-minute
limit. A launch cut off before `created` made no machine and can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/outside && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env recover 2>&1 | tee -a ~/outside/recover.log
```

**7. The first look**, about 15 minutes after the launch. The log must have three lines, in this order: `it is
locked up and answers`, `speed with ...` (five times), and `the rest: ...`. The last one says how long each file
takes and whether it fits the cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env logs -n 60
```

A line that starts with `refused:` means that the job stopped by itself before a hand was played. The rest of the
line says why. Don't start it again. If it names the outside program and something it can reach, tell the
session that keeps this kit.

**8. The result.** It works during the run too: it then says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env artifacts --download ~/outside/results --only 'outside-*.json' && python3 docs/research/runs/outside_bot/full_size/prepare.py result ~/outside/results
```

**9. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-outside.env leftovers
```

The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`,
"Spend".
