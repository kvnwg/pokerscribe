# Launch brief: the faster trainer at full size (cap $5)

`PLAN.md` says what it is for and how it is read. The manager launches it from the Mac, in this order.
Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the
project at the same time.

**Before step 1**, all three must be true:

- The pull requests of parts 1, 2 and 3 are on main.
- The lab repeat is read (`docs/research/runs/trainer_repeat/`). If one of its factors is under 4, this
  run waits until the reason is known.
- The card tables are in `~/abstraction/k200` and an earlier run's settings are in
  `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**1. The code.** The last line must be empty of changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings.** Copies the account lines of the earlier run into this run's file, and writes the
config with this checkout's commit beside it, both outside the repo. It must print `ready`, then
`sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/fast_trainer/full_size/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/fast_trainer/full_size/prepare.py sources
```

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-highcpu-64`, Spot, and a $5.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put
today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env launch --dry-run
```

**4. Launch.** This step spends the money. The upload has taken 11 minutes before, so a session runs it
in the background. A launch cut off before `created` made no machine and can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env launch
```

**5. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/fast64 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env recover 2>&1 | tee -a ~/fast64/recover.log
```

**6. The result, then the clean-up check.** `result` prints the speeds, the memory, each file against R+,
the attackers and the outcome.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env artifacts --download ~/fast64/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/fast_trainer/full_size/prepare.py result ~/fast64/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-fast64.env leftovers
```

The four strategy files (5.9 GB each) stay in the bucket under this run. The manager writes the result and
the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
