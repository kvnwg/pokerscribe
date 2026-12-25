# Launch brief: the bigger tree with 128 hands a deal (cap $7)

**Don't launch while `PLAN.md` says "open" or its answer is no.** The manager launches from the Mac, in this order, after the owner's yes. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 1:**

- `PLAN.md` has both results and its answer is to train. This folder is on main.
- The owner has said yes to the cap and to the trade-offs in `PLAN.md`, and has seen two figures: such a file is probably about 1 bb/100 behind R4 against the outside bot, and how far behind it
  is against bots that always raise the pot. The outside bot's file isn't today's best (`../../big_tree/LAUNCH.md`, "First of all", has the reason).
- The rehearsal has run once on a real Debian 12: done on 24 December 2026, passed (`dry_run/README.md`, "The same on a real Debian 12").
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

**3. The checks.** R4 is in the bucket with 5881958700 bytes. `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 500 GB disk and $7.00. If today's Spot price is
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

**5. Watch over Spot stops**, in its own window, until it says that the run finished: about 3.3 hours. **Leave it running:** after a Spot stop only this
command starts the machine again, and until then its disk costs about $2.65 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/hands-file && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env recover 2>&1 | tee -a ~/hands-file/recover.log
```

| What can go wrong | Then |
| --- | --- |
| It ends "stopped early" with a speed | Under 40,000 rounds a second at the start (about $1.27) or under 78,000 between the first two files (about $3.11). 155,000 is planned. The plan's sums have to be looked at again |
| It ends "stopped early" with a figure beside R4 | The file was clearly behind R4 after the first or the second file. About $2.02 or $3.11. Nothing sits the exam |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 40 minutes lost. After 30 failed starts in a row it makes a new machine in another zone, from the bucket |
| The cap is near | The machine stops 30 minutes before it. The files written so far and the last checkpoint are in the bucket, but **the disk stays and goes on billing**: step 6's `leftovers`, then `cleanup`, the same day |
| Only the third file exists | It doesn't sit the exam. More money is the owner's word (`../../big_tree/LAUNCH.md`, "Going on after the cap", has the way) |

**6. The result: only small files.** Never leave out `--only`: without it four strategy files of 16.5 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env artifacts --download ~/hands-file/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/prepare.py result ~/hands-file/results
```

**If it says `NO EXAM before the owner has seen this`, stop here.** The longest file is 0.6 or more behind R4, and the exam would probably be lost money. The owner gets that figure first.

**The same day, `leftovers` must find nothing.** A normal end deletes the machine and its disk. A run that ended any other way can leave a stopped machine with a 500 GB disk, about $2.65 a day. Once the files
are in the bucket, this deletes both and keeps the bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file.env leftovers
```

**7. The exam** is `../../exam/next/LAUNCH.md`, with its own yes and its own cap. Its step `prepare.py file` takes this run's folder: `~/hands-file/results`. It finds the right run by itself.

The strategy files (66 GB) and the last checkpoint (99 GB, about $2 a month) stay in the bucket until the exam is read. The manager writes the result and the actual cost into
`docs/research/experiments.md` and `MANAGER.md`, "Spend".
