# Launch brief: the training goes on (cap $9.95)

**Nothing here is launched yet.** What it costs, brings and risks is in `../LONGER.md`. The manager launches from the Mac, in this order, after the owner's yes to that page. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 0:**

- **The nine tables have said "buy"** (`../LONGER.md`, "Before any money"; `four_files.py answer`). Without that word there is no launch, whatever else is ready.
- **The first run (`hands-file-2`) has ended by itself**, with its last checkpoint and its last file in the bucket. If it stopped early, there is nothing to go on from.
- **The next exam has ended and been read** (`../../../exam/next/LAUNCH.md`). This kit changes the engine (crates `cfr` and `blueprint`), and the exam refuses a checkout with another engine. If it had to be launched again after this branch is on main, it would need the older commit.
- **Nobody has cleaned the first run's folder**: its last checkpoint, `log.jsonl`, its last strategy file, and R4 in its own run's folder.
- The owner has said yes to the cap and to the trade-offs in `../LONGER.md`. A fresh session has reviewed the plan if it comes to more than $10 with the exam after it (safeguard 4).
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72 and its whole 500 GB of disk. So **not at the same time as an exam**.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**0. What the first run ended with.** On a branch: the step takes the last file's name, size, sha256, rounds and speed from the results and writes `start.json` and `longer.json`, which are then merged to main like any change. If it says
`NOTHING WRITTEN`, there is no launch. If it says `ASK THE OWNER FIRST`, he hears that line before anything else. Step 2 refuses while the numbers aren't in.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/longer/prepare.py numbers ~/hands-file-2/results
```

**1. The code.** The last line must show no changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo under new names. The steps must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/longer/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/longer/prepare.py sources
```

**3. The bucket.** Copies the first run's last checkpoint (99 GB) and its log into this run's folder, inside the bucket: nothing comes to the Mac. It reads the checkpoint's first bytes before it copies, so a wrong one is found here and not on the
machine. It must print `the bucket is ready` and about 99.1 GB. It also looks for the two strategy files that the machine will fetch. It can be run again until the launch, and refuses once this run has files of its own. The copy costs about $2 a month until it is deleted, and this run deletes it by itself with its first own checkpoint.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/longer/prepare.py bucket
```

**4. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 500 GB disk and $9.95. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file. **Above $1.52 an hour for the machine there is no launch: ask first.** The run then doesn't fit under its cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env launch --dry-run
```

**5. Launch. This step spends the money.** It must say that **the machine will resume from** the checkpoint. If it doesn't, step 3 is missing: stop it. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env launch
```

**6. Watch over Spot stops**, in its own window, until it says that the run finished: about 5.6 hours. **Leave it running:** after a Spot stop only this command starts the machine again, and until then its disk costs about $2.65 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/hands-file-3 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env recover 2>&1 | tee -a ~/hands-file-3/recover.log
```

| What can go wrong | Then |
| --- | --- |
| It ends "stopped early" with a speed | Under 110,000 rounds a second at the start (about $1.74) or in a stretch (about $3.76 after the first file, $6.21 after the second) |
| It ends "stopped early" with a gain | The first file was clearly behind the one it went on from, or the second brought less than 0.05 bb/100. The files stay, and whether one of them sits the exam is the owner's word |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 40 minutes lost. The last stretch gets shorter by what no longer fits under the cap |
| It ends "stopped early" with minutes left | Spot stops took so much time that the next file didn't fit under the cap. The files so far stay |
| It ends "failed" | The machine and its disk delete themselves, the files and the last checkpoint stay in the bucket. Read the logs before anything is launched again |
| The cap is near | The training stops 30 minutes before it, and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: step 7's `leftovers`, then `cleanup`, the same day |

**7. The result: only small files.** Never leave out `--only`: without it three strategy files of 16.5 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env artifacts --download ~/hands-file-3/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/longer/prepare.py result ~/hands-file-3/results
```

**The same day, `leftovers` must find nothing.** A run that ended any other way than by itself can leave a stopped machine with a 500 GB disk, about $2.65 a day. Once the files are in the bucket, this deletes both and keeps the
bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env leftovers
```

**8. The exam** is a job of its own, with its own yes and its own cap. The exam that is ready (`../../../exam/next/`) is for the first run's file. A later one for this run's file needs seeds of its own, and today's best is then whatever that first exam
says.

The strategy files and the last checkpoints of both runs stay in the bucket until that exam is read. The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
