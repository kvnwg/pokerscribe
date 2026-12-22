# Launch brief: Mark 3's 4,096M on fresh deals (proposed cap $3, not approved)

**Do not launch until `PREREG.md` records Kevin's approval of the cap.** Run from Kevin's Mac, in
order, by him or by a session with his Mac attached. The run is
`PREREG.md`; the machinery is A0's (`../route_l/LAUNCH.md`). Stop at anything unexpected. Never raise
`BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**1. The code.** It must end with `sources match`.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/s1b/blueprint2/m4r/prepare.py sources
```

**2. The settings.** Copies the account lines of A0's settings into this run's file, outside the
repo. It must print `ready`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/blueprint2/m4r/prepare.py settings
```

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-highcpu-64`, Spot, and a $3.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put
today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env launch --dry-run
```

**4. Launch.** This step spends the money. It uploads 257 files first, which took 11 minutes on
22 Dec, so a session must run it in the background, never under a 10-minute limit. (A launch cut off
before `created` made no machine and can simply be run again.)

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env launch
```

**5. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-bp2 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env recover 2>&1 | tee -a ~/s1b-bp2/recover-m4r.log
```

**6. The result, then the clean-up check.** `result` prints the four conditions and the outcome.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env artifacts --download ~/s1b-bp2/m4r --only 's1b-bp2-*' && python3 docs/research/runs/s1b/blueprint2/m4r/prepare.py result ~/s1b-bp2/m4r
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-bp2-m4r.env leftovers
```

The manager writes the result and the actual cost into `docs/research/experiments.md` and
`MANAGER.md`, "Spend".
