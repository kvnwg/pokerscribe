# Launch brief: the next tree at full size (`short`, 818 million rounds, cap $7.50)

**DON'T LAUNCH THIS. The lab said no to both forms on 25 December, 18:00 UTC** (`README.md`, the top). The steps are kept as they were, for whoever takes it up again.

What it is for, what it costs and what it risks is in `README.md`. The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 0:**

- **The lab has said yes to one form** (`../README.md` and `../PLAN.md`, "The rule"). Without it there is no launch, whatever else is ready.
- **The owner has said yes** to the cap, after hearing two things. **The price of the whole answer:** this run about $6, the exam about $4, and BR6 about $2 to $2.70 if the exam says yes. **And the risk:** *"The new bot knows more bet sizes. It should do better against strong players who use them. The outside bot, which also knows them, was worse against weak players, and only the lab and the exam look at that, not this run."*
- **This kit is on main, with all checks green, and so is the lab's folder of pages** (`docs/research/runs/next_tree/`): step 0 compares this kit's menu with `trees.txt` there. For `wide` that is all. The lab's engine isn't needed and doesn't merge by itself, so leave it. `two` needs it, for the exam.
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72 cores and its whole 500 GB of disk. So **not at the same time as an exam or another rented job**.
- **The dry run has passed, off6 included** (`dry_run/README.md`).
- Nobody has cleaned the folders of `six-lean-1` (R4's file) and `hands-file-2` (big-tree's).
- **On the Mac, Git's clean-up stays off** for every pull while something runs there: `git -c gc.auto=0 -c maintenance.auto=false pull --ff-only`. The step below does it.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**0. The form.** On a branch. In place of `FORM` put `wide` or `two`, in place of `LENGTH` `short` (`README.md` says why. `long` is there too, with a cap of $9.50). It writes `form.json` and `next-tree-full.json`, which are then merged to main like any change. It refuses a menu that isn't the lab's. Step 2 refuses while this is missing.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/full_size/prepare.py form FORM LENGTH "next_tree/README.md, the reading"
```

**1. The code.** It must show no changes. GitHub's checks on main must be green: they run this kit's tests. Not on the Mac, where they can't work (they read `/proc/uptime`).

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo under new names. The first step must print `ready` **and the tree, the length and the cap of this launch: read them.** The second must print `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/full_size/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/full_size/prepare.py sources
```

**3. The bucket.** It must print `the bucket has R4 and big-tree`. It only looks.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/full_size/prepare.py bucket
```

**4. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-standard-64`, Spot, a 500 GB disk with 2,400 MB a second, and the cap of step 2. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file. **Above $1.74 an hour for the machine there is no launch: ask first.** The run then doesn't fit under its cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env launch --dry-run
```

**5. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env launch
```

**6. Watch over Spot stops**, in its own window, until it says that the run finished: about three hours (`long`: more than four). If another job waits for this one, first keep the Mac awake by itself, for ten hours, in the background: `caffeinate -i -t 36000`. The line below only does it until this run ends. **Leave it running:** after a Spot stop only this command starts the machine again, and until then its disk costs about $5.40 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/next-tree-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env recover 2>&1 | tee -a ~/next-tree-1/recover.log
```

**One look at about minute 37,** after the first save: the trainer's log has a line with `save_seconds`. Under 100 is fine. Above that a Spot stop may lose the rounds since the last save, up to 50 minutes. Nothing has to be stopped for it.

| What can go wrong | Then |
| --- | --- |
| Google refuses the disk's speed when the machine is made | Put `DISK_IOPS=4000` and `DISK_THROUGHPUT_MBPS=1000` in the settings file and launch again. Then a save takes over two minutes, so a Spot stop costs the rounds since the last one, up to 50 minutes. Every load and save is slower too, 10 to 13 minutes together, so the last file of `long` gets about 5% fewer rounds |
| It ends "failed" within minutes, and the log says something about a menu, or `isn't the one that was asked for` | The trainer doesn't know the tree, or has another one. Nothing was trained. Tell the kit's session: the config pins the engine's code, so this shouldn't happen |
| It ends "stopped early" with a speed | Under 108,000 rounds a second at the start (`short`: 91,000; about $1.80, with the last uploads), or under 95,000 (80,000) up to a file. About 175,000 and 153,000 are expected |
| It ends "stopped early" with a seat, or with what fcpa6 wins | A file is clearly over a limit of `README.md`, part 2. The files stay, and there is no exam |
| The trainer's log says `a save is put off` | Nothing is wrong: the state before is still going up to the bucket, and there is no room for a third. It is tried again every two minutes |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 60 minutes lost. **After 30 failed starts it takes a new machine with an empty disk. That costs more:** the state in the bucket can be 80 minutes old, and 183 GB have to come down first. The last file may then get fewer rounds than planned. Under 90% `result` asks |
| Hours pass before the machine is back, or the machine is dearer than planned | The job asks the cloud program when the cap comes, and ends its training 22 minutes before. The last file gets fewer rounds, and nothing else is lost |
| `result` says that the attacker with other bets didn't get through | The run is whole, only this one report is missing. The manager decides whether the exam needs it first |
| It ends "stopped early" with minutes left | Spot stops took so much time that the next file didn't fit under the cap. The files so far stay |
| It ends "failed" later | The machine and its disk delete themselves, the files and the last checkpoint stay in the bucket. Read the logs before anything is launched again |
| The cap is near | The run stops 40 minutes before it, and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: step 7, the same day. **No `cleanup` before the last results are in the bucket** (step 7) |

**7. The result: only small files.** Never leave out `--only`: without it three strategy files of 22.8 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env artifacts --download ~/next-tree-1/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/full_size/prepare.py result ~/next-tree-1/results
```

It names the file for the exam with its bytes and its sha256. It can say that nothing is broken, never that the file is better. **If it says `NOT FINISHED`, the last results may still be only on the machine's disk: don't clean up.** Start `recover` again. If that says `the budget is spent`, it won't start the machine any more: leave the disk and ask. Starting it once more only to fetch the files costs money past the cap, so it needs its own yes. If it says `NO EXAM before the manager has seen this`, the line says why.

**The same day, `leftovers` must find nothing.** A run that ended any other way than by itself can leave a stopped machine with a 500 GB disk, about $5.40 a day. Once `result` has said `DONE` or `STOPPED EARLY`, this deletes both and keeps the bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-next-tree-1.env leftovers
```

**8. The exam** is a job of its own, with its own yes, its own cap and judging seeds that only the manager hands out (`README.md`, "The exam afterwards"). The strategy files stay in the bucket until it is read. The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
