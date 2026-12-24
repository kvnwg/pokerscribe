# Launch: the next exam, the bigger tree's file (cap $4)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1:** this folder is on main, the owner has said yes, the bigger tree's training has passed, and its small results are in `~/big-tree/results` (its
own `LAUNCH.md`, step 6). On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`, `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**1. The code, then the new file.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

This takes the file's name, size and sha256 from the training's own record. It must print `wrote`. It refuses an unfinished training. Commit `file.json` by a
pull request, at the latest while the exam runs.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py file ~/big-tree/results
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, which goes into the result.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py settings && python3 docs/research/runs/exam/next/prepare.py sources
```

**3. The files in the bucket.** It prints six names with their sizes and ends with `all 6 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-next && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env recover 2>&1 | tee -a ~/exam-next/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule. During the run it says what is missing. The page is there about 50 minutes before
the job ends: the last steps are BR6 in the new file's own tree and `off6`, one more attacker. The owner gets `off6`'s line too; it decides nothing. **If the answer says "Not switched yet", R4 stays today's best until the owner's yes.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env artifacts --download ~/exam-next/results --only 'exam-*.json' && python3 docs/research/runs/exam/next/prepare.py result ~/exam-next/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-next.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container or the Mac. It decides nothing.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-next.json ~/exam-next/results
```

**10. The ledger's line**, then the result and the real cost in `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-next.json --ledger docs/research/exam_ledger.csv ~/exam-next/results
```

**Afterwards, one pull request.** If it is adopted and may be switched: `BEST = "r4"` in `tools/exam/make_config.py` becomes `BEST = "big-tree"`. Whatever the answer is:
`OLD_TABLES` there becomes `False`, because this was the second exam with the seven old tables.

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **`exam-refused.json`**: the outside bot's lock didn't hold. The run never starts it again. Don't launch again.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.
