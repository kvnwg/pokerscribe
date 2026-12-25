# Launch: the rented job after the third exam (cap $5)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project
at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**The laptop has little free disk (2.6 GB on 25 December).** So Git's own clean-up is off in step 1, and only small result files come down. No strategy file is needed on the Mac.

**Before step 1:** this folder is on main, with the repair of `blueprint respond` (the pull request with the third exam's result). The owner has said yes, to all steps or to some.
On the Mac: `~/abstraction/k200` and `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`. A step for the second stranger needs `~/abstraction/k200-second` too.

**The switches are in `steps.json`, in this folder.** `"on": "yes"` plays a step, `"on": "no"` with a reason leaves it out. If the owner's yes is for other steps than those that are on, change them there by a pull request
before step 1. **A step that waits for another branch goes on only when that branch is on main.**

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. First the price, step by step: it must be the one the owner said yes to. Then `ready` and `sources match` with the commit, which goes into the result, and the steps that are on. Read that line.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py settings && python3 docs/research/runs/exam/after/prepare.py sources
```

**3. The files in the bucket.** With steps 1 and 2 on it prints two names with their sizes and ends with `all 2 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $5.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in
the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/after-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env recover 2>&1 | tee -a ~/after-1/recover.log
```

**7. The answers.** Each step's state, and the readings that are there. It can be asked at any time. Step 1 is there after about 25 minutes, BR6 after about 75.
**If it says "A HOLE", the owner hears that first and at once.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env artifacts --download ~/after-1/results --only 'after-*.json*' && python3 docs/research/runs/exam/after/prepare.py result ~/after-1/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-1.env leftovers
```

**9. Afterwards, one pull request:** the result files and the page into `results/` here, the result and the real cost into `experiments.md` and `MANAGER.md`, "Spend".

**If something isn't as it must be**

- **"The known reading didn't repeat"** (step `folk` says REFUSED, and the job stopped): nothing of step 1 may be set beside B0's or the outside bot's tables. The rows it got are in `after-folk-known-*.json`. BR6 doesn't need them:
  it can go in a new run (`RUN_NAME=after-2`) with `folk` switched off.
- **A step says FAILED:** the others played on. Its last words stand on the page. It isn't tried again in this run.
- **A step says "not started":** its time didn't fit under the cap any more. Never raise the cap. It goes into a next job.
- **`sources` says SOURCES DIFFER:** something in `engine`, `tools` or this folder isn't the commit's. Take the two files away (`~/.config/pokerscribe/cloud-after-1.env` and `after-1.json`) only if nothing was launched yet, and start again at step 1.
- **Anything else:** look at the failed step first. The job goes on from where it stopped if it is started again.
