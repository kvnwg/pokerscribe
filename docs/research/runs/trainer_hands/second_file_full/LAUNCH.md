# Launch brief: the second file for open hands at full size (cap $5.00)

What it is for, what it costs and what it risks is in `README.md`. The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**Before step 0:**

- **The two-files lab has said yes to one form** (`docs/research/runs/council/two_files/`): the chance and the kinds. Without it there is no launch, whatever else is ready.
- **The cap.** $5 and under three hours is the size of run that the owner has allowed in advance (`CLAUDE.md`, "Small paid runs"). It adopts nothing.
- **This kit is on main, with all checks green.**
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72 cores and 350 of its 500 GB of disk. So **not at the same time as an exam or another rented job**.
- Nobody has cleaned the folders of `six-lean-1` (R4's file) and `hands-file-2` (big-tree's).
- **On the Mac, Git's clean-up stays off** for every pull while something runs there: `git -c gc.auto=0 -c maintenance.auto=false pull --ff-only`. The step below does it.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk.

**0. The form.** On a branch. In place of `CHANCE` put `0.1`, `0.2` or `0.4`, in place of `KINDS` the letters that the lab chose: `TD` or `GR`. So a `TD` file with a chance of 0.2 is `form 0.2 TD "..."`. `GTDR` is refused, and the answer says why. It writes `form.json` and `second-file-full.json`, which are then merged to main like any change. Step 2 refuses while this is missing.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/second_file_full/prepare.py form CHANCE KINDS "council/two_files/PLAN.md, the reading"
```

**1. The code.** It must show no changes. GitHub's checks on main must be green: they run this kit's tests. Not on the Mac, where they can't work (they read `/proc/uptime`).

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo under new names. The first step must print `ready` **and the chance, the kinds and the cap of this launch: read them.** The second must print `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/second_file_full/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/second_file_full/prepare.py sources
```

**3. The bucket.** It must print `the bucket has R4 and big-tree`. It only looks.

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/second_file_full/prepare.py bucket
```

**4. The checks.** `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`, Spot, a 350 GB disk with 1,500 MB a second, and $5.00. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file. **Above $1.60 an hour for the machine there is no launch: ask first.** The training would then be cut short.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env launch --dry-run
```

**5. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints `created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env launch
```

**6. Watch over Spot stops**, in its own window, until it says that the run finished: under three hours. **Leave it running:** after a Spot stop only this command starts the machine again, and until then its disk costs about $3.20 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/second-file-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env recover 2>&1 | tee -a ~/second-file-1/recover.log
```

| What can go wrong | Then |
| --- | --- |
| Google refuses the disk's speed when the machine is made | Put `DISK_IOPS=4000` and `DISK_THROUGHPUT_MBPS=1000` in the settings file and launch again. Then a save takes 1.7 minutes instead of 1.1, and one at a Spot stop only just fits into Google's two minutes |
| It ends "failed" within minutes | The trainer doesn't know the weak seats, or a file isn't the one it should be. Nothing was trained. Tell the kit's session: the config pins the engine's code, so this shouldn't happen |
| It ends "stopped early" with a speed | Under 91,000 rounds a second at the start, or under 80,000 up to a file. Something is wrong with the machine: the last file would have had under 60% of its rounds (`README.md`, part 2) |
| It ends "stopped early" at the weak tables | The file wins nothing there that `big-tree` doesn't win too. Something is broken: there is no second file from it |
| It ends "failed" at a weak table | A file can't be played, or the exam's table doesn't start. `tools/cloud` tries again by itself. If it stays, the files so far are in the bucket |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 40 minutes lost. After 30 failed starts it takes a new machine with an empty disk, and that costs more |
| Hours pass before the machine is back, or the machine is dearer than planned | The job asks the cloud program when the cap comes, and ends its training 22 minutes before. The last file gets fewer rounds, which costs little (`README.md`, part 1). Under 60% `result` asks |
| `result` says `no reading of ...` | The training is whole, one report is missing. **Without the attackers' figures the council has no price for this file,** so they have to be read elsewhere first |
| The cap is near | The run stops 30 minutes before it, and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: step 7, the same day |

**7. The result: only small files.** Never leave out `--only`: without it three strategy files of 16.5 GB come too.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env artifacts --download ~/second-file-1/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/second_file_full/prepare.py result ~/second-file-1/results
```

It names the file with its bytes and its sha256, what it wins from weak players, and what each attacker wins more from it. It prints the honest weak tables apart. The cost of an open hand that it works out isn't the one that will be used: the council's job sets that (`README.md`, part 2). If it says `ASK THE MANAGER before it plays`, the line says why. **If it says `NOT FINISHED`, the last results may still be only on the machine's disk: don't clean up.** Start `recover` again. If that says `the budget is spent`, leave the disk and ask.

**The same day, `leftovers` must find nothing.** Once `result` has said `DONE` or `STOPPED EARLY`, this deletes a machine and a disk that are left, and keeps the bucket: `python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env cleanup`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-second-file-1.env leftovers
```

**8. What comes after** is a job of its own, with its own yes and cap: the council with both files (`README.md`, part 4). The strategy files stay in the bucket until then. The manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".
