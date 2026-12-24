# Launch brief: the bigger tree's full-size training (cap $10)

`PLAN.md` says what it is for. The manager launches it from the Mac, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 40 vCPUs may run in the project at the
same time.

**Before step 1**, all of these must be true:

- Run fast64 is read and passed. Its figures are in the plan's first table. If M asks for the bigger
  machine or N for 4 or 8 hours, the settings and the config on main already say so.
- The free check is read and its rules are met (`free_check/README.md`).
- The independent review is answered.
- The owner has said yes to the cap and to the trade-offs that the plan names for them.
- The pull requests of parts 1, 2 and 3 are on main.
- The card tables are in `~/abstraction/k200`, and fast64's settings are in
  `~/.config/pokerscribe/cloud-fast64.env`.

**1. The code.** The last line must be empty of changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings.** Copies the account lines of fast64's file into this run's file, and writes the
config with this checkout's commit beside it, both outside the repo. It must print `ready`, then
`sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py sources
```

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-standard-32`, Spot, a 500 GB disk and a $10.00 budget. If today's Spot price is above
`SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env launch --dry-run
```

**4. Launch.** This step spends the money. The upload has taken 11 minutes before, so a session runs it
in the background. A launch cut off before `created` made no machine and can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env launch
```

**5. Watch over Spot stops**, in its own window, until it says the run finished (about 7.4 hours, longer
after a stop).

```bash
cd ~/pokerscribe && mkdir -p ~/big-tree && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env recover 2>&1 | tee -a ~/big-tree/recover.log
```

**What can go wrong, and what it costs**

| What | Then |
| --- | --- |
| The machine is too small | Training fails at its second start, after about 45 minutes: about $0.75. Go back to the plan, blank M |
| The speed asks for over 3 billion iterations, or is under a quarter of the planned 55,000 a second | The job stops after about 45 minutes: about $0.75. The number scale, or the machine, has to be looked at again |
| Google takes the machine away | `recover` makes a new one. It goes on from the last checkpoint in the bucket and loses 25 to 55 minutes of training |
| The cap is reached | The machine deletes itself. The files written so far and the last checkpoint are in the bucket |

**6. The result, then the clean-up check.** `result` prints the speed, the memory, how full the numbers
got, each file beside R+, and the name, size and sha256 that the exam's config needs.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env artifacts --download ~/big-tree/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py result ~/big-tree/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env leftovers
```

The four strategy files (16.5 GB each) and the last checkpoint (99 GB, about $2 a month) stay in the
bucket under this run. The checkpoint is deleted once the exam is read. The manager writes the result
and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
