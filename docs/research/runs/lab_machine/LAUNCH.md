# Launch: the lab job NAME

`JOB/` says what it is. The manager launches it from the owner's Mac, in this order, **after the owner's yes to this very job.** Stop at anything unexpected. Never raise the cap.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**1. The code.** After the pull nothing may be listed. Until step 4 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The price, the settings and the files in the bucket.** It ends with `all ... files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job JOB price && python3 docs/research/runs/lab_machine/lab.py --job JOB settings && python3 docs/research/runs/lab_machine/lab.py --job JOB files
```

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `THE_MACHINE`, Spot, and the plan's cap. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in `~/.config/pokerscribe/cloud-NAME.env`. Nothing else there may be changed.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env launch --dry-run
```

**4. Launch.** This spends the money. In the background, never under a 10-minute limit. `ready` looks at everything once more, the cap and the hours too, and if something isn't as planned nothing is launched.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job JOB ready && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env launch
```

**5. Watch over Spot stops**, in its own window, until it says that the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/NAME && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env recover 2>&1 | tee -a ~/NAME/recover.log
```

**6. The answers.** Each step's state and the pages. It can be asked at any time.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env artifacts --download ~/NAME/results --only 'after-*' && python3 docs/research/runs/lab_machine/lab.py --job JOB result ~/NAME/results
```

**7. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-NAME.env leftovers
```

**8. Afterwards, one pull request:** the page, the real cost, and the rows as the script had them, packed. `rows` lays them out.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job JOB rows ~/NAME/results ~/NAME/rows && tar czf ~/NAME/rows.tar.gz -C ~/NAME/rows .
```

**If something isn't as it must be**

- **`settings` says that a file has no sha256 yet:** once for each such file, `digest` reads it and writes it into `files.json`, which goes to main in a pull request. big-tree's small form (1 GB) may lie on the Mac already: put its path after its name. Without a path it is read once from the bucket, which costs about 12 cents.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job JOB digest big-tree-small ~/bots/big-tree/strategy.bps
```

- **`files` says that one of the plan's own files is `NOT THERE`,** because no run has made it: `put` sends the copy on the Mac, once its size and sha256 are the plan's. It never writes over anything.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job JOB put FILE_OF_THE_PLAN ~/bots/THE_COPY
```

- **`NOT READY` or `SOURCES DIFFER`:** if nothing was launched yet, take `cloud-NAME.env`, `NAME.json` and the folder `NAME-repo` out of `~/.config/pokerscribe`, and start again at step 1.
- **A step FAILED:** its last words stand on the page, and more of them in `after-STEP-last-words.txt`. Whether the job went on is in the plan. It isn't tried again in this run.
- **"not started" or "left out":** no time was left under the cap, or a step that everything needs has failed. The rows that are there can be read on any helper, with the script's own reading.
