# Launch brief: the trainer's speed on 64 cores, second run (cap $1.20)

The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 1:** this folder is on the branch or on main that is checked out. Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72. On the Mac: the card tables in `~/abstraction/k200`, and fast64's
settings in `~/.config/pokerscribe/cloud-fast64.env`.

**1. The code.** The last line must show no changes. (`gc.auto` and `maintenance.auto` off: git's own clean-up needs more disk than the Mac has free.)

```bash
cd ~/pokerscribe && git -c gc.auto=0 -c maintenance.auto=false fetch origin main && git -c gc.auto=0 checkout --detach origin/main && git status --short
```

**2. The settings and the config**, both written outside the repo. They must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/many_cores/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/many_cores/prepare.py sources
```

**3. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 50 GB disk and $1.20. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings
file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env launch --dry-run
```

**4. Launch. This step spends the money.** If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env launch
```

**5. Watch over Spot stops**, in its own window, until it says that the run finished: about 15 minutes.

```bash
cd ~/pokerscribe && mkdir -p ~/many-cores-2 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env recover 2>&1 | tee -a ~/many-cores-2/recover.log
```

**6. The result.** The last line is the answer by `PLAN.md`'s rules, the line before it the threads and the memory for the training.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env artifacts --download ~/many-cores-2/results
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/many_cores/prepare.py result ~/many-cores-2/results
```

**The same day, `leftovers` must find nothing.** The machine and its disk delete themselves, however the run ends.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-many-cores-2.env leftovers
```

| What can go wrong | Then |
| --- | --- |
| It says `NOT FINISHED` | The notes above it say why: a start whose program died (given up, the others went on), or the time limit. The table still shows every leg that ended |
| Google takes the machine away | `recover` makes a new one, which does the rest. About $0.45 more |
| A profile is missing | Only the explanation is thinner. The answer doesn't need it |

What to do with the answer: `README.md`, "The training after this test".
