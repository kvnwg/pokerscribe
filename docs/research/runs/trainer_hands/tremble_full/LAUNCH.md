# Launch brief: the bigger tree with a trembling hand (cap $6.00)

**Nothing here is launched yet.** What it is for, what it costs and what it risks is in `README.md`. The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 0:**

- **The free check has said yes** (`../tremble/README.md`, "The reading", and the stop lines in `README.md` here). Without it there is no launch, whatever else is ready.
- **This branch is on main, with all checks green.** The trainer's option isn't in the engine that trained big-tree.
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72 cores and its whole 500 GB of disk. So **not at the same time as an exam or the other rented job**.
- Nobody has cleaned the folders of `six-lean-1` (R4's file) and `hands-file-2` (big-tree's).
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**0. The hand.** On a branch: the form (`plain` or `corrected`), the chance, and the page that says yes. It writes `hand.json` and `tremble-full.json`, which are then merged to main like any change. Step 2 refuses while this is missing. For example:

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/tremble_full/prepare.py hand plain 0.01 "trainer_hands/tremble/README.md, the reading"
```

**1. The code.** The last line must show no changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo under new names. The steps must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/tremble_full/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/tremble_full/prepare.py sources
```

**3. The bucket.** It must print `the bucket has R4 and big-tree`. It only looks.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/tremble_full/prepare.py bucket
```

**4. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 500 GB disk and $6.00. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file. **Above $1.52 an hour for the machine there is no launch: ask first.** The run then doesn't fit under its cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env launch --dry-run
```

**5. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env launch
```

**6. Watch over Spot stops**, in its own window, until it says that the run finished: about three and a quarter hours. **Leave it running:** after a Spot stop only this command starts the machine again, and until then its disk costs about $2.65 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/hands-file-3 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env recover 2>&1 | tee -a ~/hands-file-3/recover.log
```

| What can go wrong | Then |
| --- | --- |
| It ends "failed" within minutes, and the log says `the trainer trains with None` | The engine on the machine doesn't know the hand: step 0's merge or this branch is missing on main. Nothing was trained |
| It ends "stopped early" with a speed | Under 140,000 rounds a second at the start (about $1.40, with the last uploads) or in a stretch (about $2.30 after the first file, $3.50 after the second). big-tree made 198,613 |
| It ends "stopped early" with a seat | A file is clearly more than 1.5 (the first) or 0.75 (the second) bb/100 behind the finished big-tree in one of the two seatings. The files stay, and there is no exam |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 40 minutes lost. The last file then gets fewer rounds than big-tree's, and `result` says how many |
| It ends "stopped early" with minutes left | Spot stops took so much time that the next file didn't fit under the cap. The files so far stay |
| It ends "failed" later | The machine and its disk delete themselves, the files and the last checkpoint stay in the bucket. Read the logs before anything is launched again |
| The cap is near | The training stops 30 minutes before it, and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: step 7's `leftovers`, then `cleanup`, the same day |

**7. The result: only small files.** Never leave out `--only`: without it three strategy files of 16.5 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env artifacts --download ~/hands-file-3/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/tremble_full/prepare.py result ~/hands-file-3/results
```

It names the file for the exam with its bytes and its sha256. If it says `NO EXAM before the manager has seen this`, one seating against big-tree reads worse than the exam allows.

**The same day, `leftovers` must find nothing.** A run that ended any other way than by itself can leave a stopped machine with a 500 GB disk, about $2.65 a day. Once the files are in the bucket, this deletes both and keeps the bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-3.env leftovers
```

**8. The exam** is a job of its own, with its own yes, its own cap and judging seeds that only the manager hands out (`README.md`, "The exam afterwards"). The strategy files stay in the bucket until it is read. The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
