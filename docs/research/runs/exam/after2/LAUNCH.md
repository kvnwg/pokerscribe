# Launch: the second rented job (cap $4)

`PLAN.md` says what it is. The manager launches it from the owner's Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.
**Only when the first job's machine is gone:** nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**The laptop has little free disk.** Git's own clean-up is off in step 1, and only small result files come down.

**Before step 1:** this folder is on main. On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`, `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`, and the last training's small record, `~/hands-file-2/results/s1b-bp2-summary.json`. The third exam needed all four, so they should be there.
If only the record is missing:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-hands-file-2.env artifacts --download ~/hands-file-2/results --only 's1b-bp2-summary.json'
```

**The switches are in `steps.json`, in this folder.** `"on": "no"` with a `"why off"` leaves a step out, by a pull request before step 1.

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. First the price. Then `ready: small, where, longer`, and `sources match` with the commit, which goes into the result.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 settings && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 sources
```

**3. The files in the bucket.** It ends with `all 7 files are there`: our best file and its three shorter trainings, R4, and the two strangers.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/after-2 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env recover 2>&1 | tee -a ~/after-2/recover.log
```

**7. The answers.** Each step's state, and the readings that are there. It can be asked at any time: `small` after about 22 minutes, `where` after about 62 (its first page earlier), `longer` after about 75.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env artifacts --download ~/after-2/results --only 'after-*.[jt]*' && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 result ~/after-2/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env leftovers
```

**9. Afterwards, one pull request:** the result files and the page into `results/` here, the result and the real cost into `experiments.md` and `MANAGER.md`, "Spend".

**10. If the owner wants to play against our best bot at home** (only if `small` says done; about 1.3 GB, and the size stands on the page). The owner's own page for it, with all the steps, is `docs/PLAY_OUR_BEST_BOT.md`. Its step 3 does the same as these two lines, and can be done again after an interruption.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && mkdir -p ~/bots/big-tree/tables && cp ~/abstraction/k200/flop.abs ~/abstraction/k200/turn.abs ~/abstraction/k200/river.abs ~/bots/big-tree/tables/
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env artifacts --download ~/bots/big-tree --only 'after-big-tree-small.bps' && mv ~/bots/big-tree/after-big-tree-small.bps ~/bots/big-tree/strategy.bps
```

**If something isn't as it must be**

- **`settings` says a record isn't there, or is another training's:** the command under "Before step 1". Never type a checksum by hand.
- **A step says FAILED:** the others played on. Its last words stand on the page. It isn't tried again in this run.
- **A step says "not started":** its time didn't fit under the cap any more. Never raise the cap. It goes into a next job.
- **`small` failed at its check:** nothing was kept, and the big file is as it was. The page says why.
- **`sources` says SOURCES DIFFER:** something in `engine`, `tools`, `../after/` or this folder isn't the commit's. Take the two files away (`~/.config/pokerscribe/cloud-after-2.env` and `after-2.json`) only if nothing was launched yet, and start again at step 1.
- **Anything else:** look at the failed step first. The job goes on from where it stopped if it is started again.
