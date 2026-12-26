# Launch brief: the one tree at full size (818 million rounds)

**DON'T LAUNCH THIS YET.** `form.json` is empty, so no step below runs. `README.md`, part 6, says what has to happen first.

What it is for, what it costs and what it risks is in `README.md`. The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**One word chooses the tree. What hangs on it, to compare with what the steps print:**

| | `six` | `six2` | `wide` |
| --- | --- | --- | --- |
| Machine, Spot | c4a-highcpu-64 | c4a-standard-64 | c4a-standard-64 |
| Disk | 350 GB, 1,800 MB a second | 500 GB, 2,400 | 500 GB, 2,400 |
| **Cap** | **$6.50** | $9.00 | $7.50 |
| **No launch above this price of the machine, an hour** | $1.50 | $1.74 | $1.74 |
| Slowest speed at the start, and up to a file | 85,000 and 75,000 | 71,000 and 62,000 | 91,000 and 80,000 |
| Expected | about 157,000 and 137,000 | 125,000 and 109,000 | 159,000 and 139,000 |
| How long | about three hours | four | three and a quarter |

`six2` is in the kit and out of the race: the lab's tree with a second first raise was worse (`README.md`). `wide` is the tree of `../full_size/` again.

**Before step 0:**

- **The last free test has said which one:** `six` against `wide` (`../../shared_tree/DECIDE.md`, "The rule").
- **The owner has said yes** to the cap, after hearing two things. **The price of the whole answer:** this run, the exam about $4, and BR6 about $2 to $2.70 if the exam says yes. **And the risk:** *"The new bot knows more bets, with `six` big raises among them. It should do better against strong players and against somebody who learns. Against weak players who raise big it may win less, because it folds more, and only the lab and the exam look at that, not this run."*
- **This kit, the shared tree's engine and its folder of pages are on main, with all checks green.** Step 0 compares this kit's menu with `docs/research/runs/shared_tree/trees.txt` there. Without the engine the trainer refuses the tree.
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72 cores and 350 GB or all of its 500 GB of disk. So **not at the same time as an exam or another rented job**.
- **The dry run has passed** (`dry_run/README.md`), with the engine that is on main now.
- Nobody has cleaned the folders of `six-lean-1` (R4's file) and `hands-file-2` (big-tree's).
- **On the Mac, Git's clean-up stays off** for every pull while something runs there: `git -c gc.auto=0 -c maintenance.auto=false pull --ff-only`. The step below does it.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**0. The form.** On a branch. In place of `FORM` put `six` or `wide`, and in place of `PAGE` the page with the reading. It writes `form.json` and `one-tree-full.json`, which are then merged to main like any change. It refuses a menu that isn't the lab's. Step 2 refuses while this is missing.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py form FORM "PAGE"
```

**1. The code.** It must show no changes. GitHub's checks on main must be green: they run this kit's tests. Not on the Mac, where they can't work (they read `/proc/uptime`).

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo under new names. The first step must print `ready` **and the tree, the machine and the cap of this launch: read them.** The second must print `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py sources
```

**3. The bucket.** It must print `the bucket has R4 and big-tree`. It only looks.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py bucket
```

**4. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows the machine, Spot, the disk and the cap of the table above. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file. **Above the table's price there is no launch: ask first.** The run then doesn't fit under its cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env launch --dry-run
```

**5. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env launch
```

**6. Watch over Spot stops**, in its own window, until it says that the run finished. If another job waits for this one, first keep the Mac awake by itself, for ten hours, in the background: `caffeinate -i -t 36000`. The line below only does it until this run ends. **Leave it running:** after a Spot stop only this command starts the machine again, and until then its disk costs about $4 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/one-tree-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env recover 2>&1 | tee -a ~/one-tree-1/recover.log
```

**One look at about minute 60,** after the first save: the trainer's log has a line with `save_seconds`. Under 100 is fine. Above that a Spot stop may lose the rounds since the last save, up to 30 minutes (`six2` and `wide`: 50). Nothing has to be stopped for it.

| What can go wrong | Then |
| --- | --- |
| Google refuses the disk's speed when the machine is made | Put `DISK_IOPS=4000` and `DISK_THROUGHPUT_MBPS=1000` in the settings file and launch again. Then a save of `six` takes 1.2 minutes, which fits into Google's two. `six2` and `wide` take 2 and 2.3: a Spot stop may then cost the rounds since the last save. Every load and save is slower too, up to 10 minutes together |
| It ends "failed" within minutes, and the log says something about a menu, or `isn't the one that was asked for` | The trainer doesn't know the tree, or has another one. Nothing was trained. Tell the kit's session: the config pins the engine's code, so this shouldn't happen |
| It ends "stopped early" with a speed | Rounds a second under the table's numbers. At the start that has cost about $1.20 (`six2` and `wide`: $1.50), with the last uploads |
| It ends "stopped early" with a seat, or with what fcpa6 wins | A file is clearly over a limit of `README.md`, part 3. The files stay, and there is no exam |
| The trainer's log says `a save is put off` | Nothing is wrong: the state before is still going up to the bucket, and there is no room for a third. It is tried again every two minutes |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 60 minutes lost. **After 30 failed starts it takes a new machine with an empty disk. That costs more:** the state in the bucket can be 50 minutes old, and up to 180 GB have to come down first. The last file may then get fewer rounds than planned. Under 90% `result` asks |
| Hours pass before the machine is back, or the machine is dearer than planned | The job asks the cloud program when the cap comes, and ends its training 22 minutes before. The last file gets fewer rounds, and nothing else is lost |
| `result` says that the attacker with other bets didn't get through | The run is whole, only this one report is missing. The manager decides whether the exam needs it first |
| It ends "stopped early" with minutes left | Spot stops took so much time that the next file didn't fit under the cap. The files so far stay |
| It ends "failed" later | The machine and its disk delete themselves, the files and the last checkpoint stay in the bucket. Read the logs before anything is launched again |
| The cap is near | The run stops 30 minutes before it (`six2` and `wide`: 40), and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: step 7, the same day. **No `cleanup` before the last results are in the bucket** (step 7) |

**7. The result: only small files.** Never leave out `--only`: without it three strategy files of 12 to 23 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env artifacts --download ~/one-tree-1/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py result ~/one-tree-1/results
```

It names the file for the exam with its bytes and its sha256. It can say that nothing is broken, never that the file is better. **If it says `NOT FINISHED`, the last results may still be only on the machine's disk: don't clean up.** Start `recover` again. If that says `the budget is spent`, it won't start the machine any more: leave the disk and ask. Starting it once more only to fetch the files costs money past the cap, so it needs its own yes. If it says `NO EXAM before the manager has seen this`, the line says why.

**The same day, `leftovers` must find nothing.** A run that ended any other way than by itself can leave a stopped machine with its disk, about $4 to $5.40 a day. Once `result` has said `DONE` or `STOPPED EARLY`, this deletes both and keeps the bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env leftovers
```

**8. The exam** is a job of its own, with its own yes, its own cap and judging seeds that only the manager hands out (`README.md`, "The exam afterwards"). The strategy files stay in the bucket until it is read. The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
