# Launch: council-2 (cap $4)

`README.md` says what it is. The manager launches it from the owner's Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1:** this folder is on main, and `v2.json` says `"final": "yes"`. **It says no, because this job isn't bought** (`README.md`, at the top). While it does, `price` in step 2 works and `settings` refuses. Then the final words come first, one command (`README.md`, "What V2 can be"), in a pull request of their own.
On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second` and `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`. No strategy file is needed there, and only small result files come down.

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. First the price, step by step. Then `ready` and `sources match` with the commit, which goes into the result, and the seven steps.

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_2/prepare.py price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_2/prepare.py settings && python3 docs/research/runs/council/next_version/council_2/prepare.py sources
```

**3. The files in the bucket.** Two names with their sizes, and `all 2 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/council/next_version/council_2/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/council-2 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env recover 2>&1 | tee -a ~/council-2/recover.log
```

**7. The answers.** It can be asked at any time: the prices are there after about 29 minutes, the trick after about 40. Until everything is there the first line says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env artifacts --download ~/council-2/results --only 'after-*' && python3 docs/research/runs/council/next_version/council_2/prepare.py result ~/council-2/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-council-2.env leftovers
```

**9. Afterwards, one pull request:** the result files and the page into `results/` here, the result and the real cost into `experiments.md` and `MANAGER.md`, "Spend".

**If something isn't as it must be**

- **"The known reading didn't repeat"** (step `price` says FAILED, and so do the steps after it, because they need its price): the machine doesn't play as the lab did. Nothing was counted. The rows it got are in `after-price-known-*.json`.
- **One or two sessions of the known reading `councils` came out different:** that is allowed, and the job goes on.
- **The trick or the planner says No for a form:** the other one goes on alone. If both are out, the later steps end at once with nothing played. That is a result.
- **`settings` says that the words in `v2.json` are still open:** nobody has said yet which forms passed their own tests. Nothing to launch.
- **A step says FAILED:** the others played on, but without `price` none of them can. Its last words stand on the page. It isn't tried again in this run.
- **`sources` says SOURCES DIFFER:** something in `engine`, `tools` or this folder isn't the commit's. Take the two files away (`~/.config/pokerscribe/cloud-council-2.env` and `council-2.json`) only if nothing was launched yet, and start again at step 1.
- **Anything else:** look at the failed step first. The job goes on from where it stopped if it is started again.
