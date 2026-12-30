# Launch: council-3 (cap $5)

`README.md` says what it is. The manager launches it from the owner's Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1:** this folder is on main, the second file has been trained and is in the bucket, and `lab.json` is whole. `prepare.py lab` says what is missing there. That page is filled in one pull request of its own: what the lab chose, where the second file lies, its size and checksum, and the three attackers' figures as the training's `result` prints them. If V2's words in it are others than today, `prepare.py known BIN` comes with it (a minute on a free container).
On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second` and `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`. No strategy file is needed there, and only small result files come down.

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. First the page, which must be whole, and the price, step by step. Then `ready` and `sources match` with the commit, which goes into the result, and the eleven steps.

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_3/prepare.py lab && python3 docs/research/runs/council/next_version/council_3/prepare.py price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_3/prepare.py settings && python3 docs/research/runs/council/next_version/council_3/prepare.py sources
```

**3. The files in the bucket.** Three names with their sizes, and `all 3 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_3/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $5.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/council-3 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env recover 2>&1 | tee -a ~/council-3/recover.log
```

**7. The answers.** It can be asked at any time. The first line of the council's page is one of these: THE EXAM IS FOR T, or V. NOBODY, today's bot stays. NOT YET, and what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env artifacts --download ~/council-3/results --only 'after-*' && python3 docs/research/runs/council/next_version/council_3/prepare.py result ~/council-3/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-3.env leftovers
```

**9. Afterwards, one pull request:** the result files and the page into `results/` here, the result and the real cost into `experiments.md` and `MANAGER.md`, "Spend".

**If something isn't as it must be**

- **"The known reading didn't repeat"** (step `plain` says FAILED, and so do all steps after it but the river's): the machine doesn't play as the lab did. Nothing was counted and BR6 wasn't paid for. The rows it got are in `after-plain-known-councils.json`.
- **One, two or three sessions of the known reading came out different:** that is allowed, and the job goes on.
- **`br6` says FAILED or "no time":** the prices are made without it, and the answer is NOT YET. The page says up to which win of BR6 these prices would be enough. BR6 can then be asked alone, for about $1.40.
- **"No price holds", or the trick says No:** a form that isn't as safe as today's bot isn't played any further. If that is all of them, the later steps end at once with nothing played, and only the river's go on. That is a result.
- **`settings` says what is missing in `lab.json`:** nothing to launch.
- **A step says FAILED:** the others played on, but without `price` none of the council's can. Its last words stand on the page. It isn't tried again in this run.
- **`sources` says SOURCES DIFFER:** something in `engine`, `tools` or this folder isn't the commit's. Take the two files away (`~/.config/pokerscribe/cloud-council-3.env` and `council-3.json`) only if nothing was launched yet, and start again at step 1.
- **Anything else:** look at the failed step first. The job goes on from where it stopped if it is started again.
