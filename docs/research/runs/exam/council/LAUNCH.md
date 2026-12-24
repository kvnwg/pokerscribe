# Launch: the council's exam (cap $5)

**24 December, 13:13 UTC: on hold.** The next exam is `../outside/` (#362). This kit is kept for the council on R4. The council's code changes on main from today on, so step 2 below will
say `THE COUNCIL CHANGED`, and rightly so: whoever launches this kit later freezes the council again first, and fills `settings.json` from that freeze.

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**What has to be on main first.** Each only after its checks are green:

| Pull request | What it brings | Why the launch needs it |
| --- | --- | --- |
| #351 | The council, frozen | It is the version. **Merged on 24 December, 11:32 UTC** |
| #355 | The next exam's kit | BR6 trained three times as long, so that a known bad version can't slip through. **Merged on 24 December, 12:59 UTC** |
| #359 | This folder, with the owner's word in `settings.json` | The config, the page's words and these steps |

**The council must be frozen again first.** The outside bot's reader, pieces of #357 and perhaps the safer council (#363) go into crates the council is built from. Step 2 then says
`THE COUNCIL CHANGED` and stops. The council's session shows that its moves are the same to the last digit, or measures the new version, and writes the new freeze into `settings.json`. The free check
(step 0) is played again too, unless every move is the same.

**And three words before step 1:**

- The owner's yes to this launch and its cap.
- The owner's answer to whether it is enough that the attackers never see the council itself (`PLAN.md`, "Needs a decision", 1). It stands in
  `settings.json`, `owner on memory`, in the owner's own words. While it is empty no config is written.
- R4 is still `BEST` in `tools/exam/make_config.py`. If another file was adopted first, stop: this page has R4's figures. The file underneath the council is named there in
  one place, `COUNCIL_ON`.

On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`, `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**0. The free check: done and passed** on 24 December with the frozen settings (`QUESTIONS.md`, "The free check"). Nothing to do here unless the council changes.
Then it is played again, $0, on a free container: the council and the file alone play the exam's tables on small files, the other seating too
(`QUESTIONS.md`, "The other seating"). `BEST` is a lab file of our own, `STRANGER` one with other card tables, each with its card tables after a colon. It must
end with `Nothing here stops the launch.` If it says STOP: no launch, and the owner hears it first. 300 sessions took 90 minutes on 4 cores, beside other work.

```bash
cd ~/pokerscribe/engine && cargo build --release -p exam && cd .. && python3 docs/research/runs/exam/council/free_check.py engine/target/release/exam BEST BEST,STRANGER 300
```

**1. The code**, and the commit that froze the council, which a squashed merge leaves out of main. After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git fetch origin pull/351/head && git status --short
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, that
`settings.json` is in it, and that the council is the one that was frozen. While a setting is blank it refuses and names it.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/council/prepare.py settings && python3 docs/research/runs/exam/council/prepare.py sources
```

**3. The files in the bucket.** It prints five names with their sizes and ends with `all 5 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/council/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $5.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-council && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env recover 2>&1 | tee -a ~/exam-council/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule, and what the exam can't see. During the run it says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env artifacts --download ~/exam-council/results --only 'exam-*.json' && python3 docs/research/runs/exam/council/prepare.py result ~/exam-council/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container or the Mac. It decides nothing.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-council.json ~/exam-council/results
```

**10. The ledger's line**, then the result and the real cost in `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-council.json --ledger docs/research/exam_ledger.csv ~/exam-council/results
```

**R+'s play before the flop, if it is there.** The job's last step tries to cut it out of R+ and pack it, 16 seconds in the lab (`exam-before-the-flop.pack`, 2 MB for a lab file, 15 at most). With it, later files can be attacked
on a free machine. It needs the program of #364. Without it the job logs one line and is done all the same.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-council.env artifacts --download ~/exam-council/kept --only 'exam-*.pack'
```

**Afterwards, one pull request** with the result. `BEST` in `tools/exam/make_config.py` stays `"r4"`, whatever the answer is (`PLAN.md`, "Needs a decision", 3).
`OLD_TABLES` there becomes `False` if this was the second exam with the seven old tables.

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **`exam-refused.json`**: the outside bot's lock didn't hold. The run never starts it again. Don't launch again.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.
