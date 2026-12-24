# Launch brief: the bigger tree with 128 hands a deal (cap $6)

**Don't launch while `PLAN.md` says "open" or its answer is no.** The manager launches from the Mac, in this order, after the owner's yes. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 1:**

- `PLAN.md` has both results and its answer is to train. This folder is on main.
- The owner has said yes to the cap and to the trade-offs in `PLAN.md`. The outside bot's file isn't today's best (`../../big_tree/LAUNCH.md`, "First of all", has the reason).
- The rehearsal has run once on a real Debian 12 (`dry_run/README.md`, "Not done").
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**1. The code.** The last line must show no changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo. They must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/prepare.py sources
```

**3. The checks.** R4 is in the bucket with 5881958700 bytes. `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 520 GB disk and $6.00. If today's Spot price is
above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-hands-file.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-4096000000.bps" | awk '{print $1}'
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env launch --dry-run
```

**4. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env launch
```

**5. Watch over Spot stops**, in its own window, until it says that the run finished: about 2.7 hours.

```bash
cd ~/pokerscribe && mkdir -p ~/hands-file && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env recover 2>&1 | tee -a ~/hands-file/recover.log
```

| What can go wrong | Then |
| --- | --- |
| The speed is under 78,000 rounds a second (155,000 is planned) | The job stops after about 35 minutes: about $0.90. The plan's sums have to be looked at again |
| It ends "stopped early" | The file was clearly behind R4 at a third or at two thirds. About $2.26 or $3.20. Nothing sits the exam |
| Google takes the machine away | `recover` makes a new one. It goes on from the last checkpoint and loses at most 30 minutes of training and 15 of building |
| The cap is near | The machine deletes itself 30 minutes before it. The files written so far and the last checkpoint are in the bucket |
| Only the third file exists | It doesn't sit the exam. More money is the owner's word (`../../big_tree/LAUNCH.md`, "Going on after the cap", has the way) |

**6. The result: only small files.** Never leave out `--only`: without it four strategy files of 16.5 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env artifacts --download ~/hands-file/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/prepare.py result ~/hands-file/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env leftovers
```

**7. The exam** is `../../exam/next/LAUNCH.md`, with its own yes and its own cap. Its step `prepare.py file` takes this run's folder: `~/hands-file/results`. It finds the right run by itself.

The strategy files (66 GB) and the last checkpoint (99 GB, about $2 a month) stay in the bucket until the exam is read. The manager writes the result and the actual cost into
`docs/research/experiments.md` and `MANAGER.md`, "Spend".
