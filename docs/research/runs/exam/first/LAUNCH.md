# Launch: the first real exam (cap $4)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**A. Long before** (none of it waits for the second stranger): the owner's yes, and on main this folder, the outside bot's fix (#346) and the
second stranger's kit (#349). Its card tables are in `~/abstraction/k200-second` since its own launch.

**B. Within minutes of the second stranger's pass.** Steps 1 to 5 take about five minutes, and no merge is waited for.

**Which commit the config is made from:** main as step 1 pulls it. The config pins the content of `engine/`, of the exam's own programs in
`tools/` and of `file.json`, not a commit's name. So `file.json` may still be uncommitted, or come in by a commit of its own before or after
step 2: the config is the same. From step 1 to step 5 don't pull anything else. If `engine/` or `tools/` changes, step 2 says `SOURCES DIFFER`.

**1. The code, then the second stranger.** After the pull nothing may be listed.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

This fills in the blank, and refuses if the stranger didn't pass. It must print `wrote` and the file's path. Leave it out if `file.json` is
on main already. Commit the file by a pull request, at the latest while the exam runs. The stranger's own page names another command for the
config after this one: for this exam it is step 2 here.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py exam ~/stranger2/results
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, which goes into the
result. Before the launch the same second command may be repeated at any time.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/first/prepare.py settings && python3 docs/research/runs/exam/first/prepare.py sources
```

**3. The files in the bucket.** It prints seven names with their sizes and ends with `all 7 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/first/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-first && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env recover 2>&1 | tee -a ~/exam-first/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule. During the run it says what is missing. The page is there about 15 minutes before
the job ends: the last step is BR6 in L4096's own tree. **If the answer says "Not switched yet", the base stays until the owner's yes.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env artifacts --download ~/exam-first/results --only 'exam-*.json' && python3 docs/research/runs/exam/first/prepare.py result ~/exam-first/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-first.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container or the Mac. It decides nothing.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-first.json ~/exam-first/results
```

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **`exam-refused.json`**: the outside bot's lock didn't hold. The run never starts it again. Don't launch again.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.

The manager adds the ledger lines (`python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-first.json --ledger
docs/research/exam_ledger.csv ~/exam-first/results`), the result and the real cost to `experiments.md` and `MANAGER.md`, "Spend".
