# Launch: the council at full size (cap $5)

The owner approved it on 23 Dec 2026 (`PLAN.md`). Run from the owner's Mac, in order, by the owner or
by a session with that Mac attached. Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing
else of more than 8 vCPUs may run in the project at the same time.

**1. The code.** It must end with `sources match`.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/council_full_size/prepare.py sources
```

**2. The settings.** Copies the account lines of an earlier run's settings into this run's file,
outside the repo. It must print `ready`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/council_full_size/prepare.py settings
```

**3. The files in the bucket.** It must print three lines: `strategy-4096000000.bps 5881958700`,
`route-l-4096000000.bps 14664264888` and `s1b-bp2-stage-s4096.json` with a small size.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-council.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-4096000000.bps" "gs://$B/runs/s1b-bp2-route-l/artifacts/route-l-4096000000.bps" "gs://$B/runs/s1b-bp2-route-l/artifacts/s1b-bp2-stage-s4096.json" | awk '/gs:/ {n = split($NF, p, "/"); print p[n], $1}'
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must
show `c4a-highcpu-64`, Spot, and a $5.00 budget. If today's Spot price is above
`SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env launch --dry-run
```

**5. Launch.** This step spends the money. A session runs it in the background, never under a
10-minute limit. (A launch cut off before `created` made no machine and can simply be run again.)

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/council && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env recover 2>&1 | tee -a ~/council/recover.log
```

**7. The result.** Prints every table and the verdict. It works during the run too: it then says
what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env artifacts --download ~/council/results --only 'council-*.json' && python3 docs/research/runs/council_full_size/prepare.py result ~/council/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council.env leftovers
```

The manager writes the result and the actual cost into `docs/research/experiments.md` and
`MANAGER.md`, "Spend".
