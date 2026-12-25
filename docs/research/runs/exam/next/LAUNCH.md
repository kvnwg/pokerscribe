# Launch: the next exam, the bigger tree's file, alone and with the safer council (cap $4)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1:** this folder is on main, the owner has said yes, the bigger tree's training has passed, and its small results are in `~/hands-file/results` (`../../trainer_hands/full_size/LAUNCH.md`).
**If that page says that the longest file reads 0.6 or more behind R4, there is no exam before the owner has seen that figure.** On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`,
`~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**The switch: does the council's version sit?** It is `council` in `settings.json`, in this folder. It says "no": only the plain file sits. Once the two free tests on the bigger tree's lab files have
passed, a pull request changes two lines, and it must be on main before step 1:

- `"council": "yes"`
- `"free tests"`: one or two sentences with the figures of both tests, and where they are written down. They are printed on the answer page.

Leave `council's code` as it is. It is the mark of the engine's code that was seen to play the frozen council's very hands. If the owner says something else for this exam about the attackers or the
two steps, his words go into `owner on memory` and `owner on two steps`. **If a free test fails, the switch stays on "no"**, and the plain file's exam goes on without it.

**1. The code, then the new file.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

This takes the file's name, size and sha256 from the training's own record. It must print `wrote`. It refuses an unfinished training. Commit `file.json` by a
pull request, at the latest while the exam runs.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py file ~/hands-file/results
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, which goes into the result, and whether the council's version sits. Read that line.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py settings && python3 docs/research/runs/exam/next/prepare.py sources
```

**3. The files in the bucket.** It prints six names with their sizes and ends with `all 6 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/next/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

**The training's machine and its disk must be gone first.** The project may have 500 GB of fast disks in us-central1 in all, and the training's disk takes all of it. This exam's needs 140. So if `leftovers` still names
the training's disk, take it away as the training's own `LAUNCH.md` says, once its files are safely in the bucket.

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

**7. The answer.** The scorecards, then the plan's own rule for the pair of verdicts, then the table for the owner's choice between the two bots. During the run it says what is missing. The plain file's
answer is there after about 55 minutes, the council's after about 86. The job goes on for about 50 more: `off6`, one more attacker, then BR6 in the new file's own tree. The owner gets `off6`'s line too; it decides nothing.
**If the answer says "Until the owner has said yes to that figure", R4 stays today's best until his yes. Which bot is fielded is his word in every case.**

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

**Afterwards, one pull request.** If the plain file is adopted and may be switched: `BEST = "r4"` in `tools/exam/make_config.py` becomes `BEST = "big-tree"`. The council's version alone changes nothing there.
`council` in `settings.json` goes back to "no".

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **"THE COUNCIL'S CODE IS ANOTHER ONE"** (step 2, only with the switch on "yes"): somebody has changed the engine since. Don't write the new mark in by hand. Either
  `same_council.py` says that the hands are still the same, on lab files, about an hour at $0 on a free container, and then the mark that `prepare.py code` prints goes in. Or the switch stays on "no".
- **The time runs out.** The finished tables stay in the bucket, and `prepare.py result` says what has an answer. Never raise the cap. If only BR6 in the new tree is missing, the owner decides on the rest.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.
