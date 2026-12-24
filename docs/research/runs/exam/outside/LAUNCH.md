# Launch: the outside bot's file with the council, and R4 with river search (cap $5)

`PLAN.md` says what it is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything
unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write
or the repo. Write `<project>`, `<bucket>`, `<account>`.

**Before step 1, all of these:**

- `settings.json` in this folder is filled (`PLAN.md`, "What sits it"). Every version has one line there, the name of its frozen page: what isn't ready says `no`, and changes nothing for the others.
- The code of every version that sits is on main, with this folder. **The council needs the repair of pull request 370** (`PLAN.md`, "Two steps"): without it its few sessions say far too little.
- The council on this file, and the search, have each had their own free check and their own freeze. Their frozen pages in this folder have no blanks left, and the council's is the one of decision 5.
- The owner has said yes to this launch and its cap, and has answered the decisions in `PLAN.md`. The answers stand in `settings.json` in the owner's own words: `owner on the file`,
  `owner on memory` and `owner on two steps`. The last one may stay blank. Then results are read in one step. That takes much longer: `b-council` alone 2 to 3 hours, and with `r4-river` it may not fit (`PLAN.md`, "Does it fit"). Ask the manager first.
- `b-river` says `no`: its free match failed. `r4-river` passed its match, and says `no` if the test among five of B fails (`PLAN.md`, "What can still stop them"). `b` says `no`: it then only measures.
- The size of the search is set already. If a frozen page names more than 5 core seconds a session, stop: the times in `PLAN.md` are then wrong.
- R4 is still `BEST` in `tools/exam/make_config.py`. If another file was adopted first, stop: this page has R4's figures.

On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`, `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`. The outside bot's file isn't needed there: the machine
downloads it from its public page, 28 GB in a few minutes.

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, that
`settings.json` is in it, and that the council and the search are the ones that were frozen, or that none sits it, and how results are read. While a setting is blank it refuses and names it.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/outside/prepare.py settings && python3 docs/research/runs/exam/outside/prepare.py sources
```

**3. The files in the bucket.** It prints five names with their sizes and ends with `all 5 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/outside/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $5.00
budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-outside && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env recover 2>&1 | tee -a ~/exam-outside/recover.log
```

**7. The answer.** The scorecards of all versions, then the plan's own rule, and what the exam can't see. During the run it says what is missing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env artifacts --download ~/exam-outside/results --only 'exam-*.json' && python3 docs/research/runs/exam/outside/prepare.py result ~/exam-outside/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-outside.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container or the Mac. It decides nothing.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-outside.json ~/exam-outside/results
```

**10. The ledger's line**, then the result and the real cost in `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-outside.json --ledger docs/research/exam_ledger.csv ~/exam-outside/results
```

**Afterwards, one pull request** with the result. Which of several is the bot stands on the page of step 7. `BEST` in `tools/exam/make_config.py` stays R4: a yes to a bot changes nothing for our own files
(`PLAN.md`, "What each verdict means"). `OLD_TABLES` there becomes `False` if this was the second exam with the seven old tables.

**The next version**, the council and search on the river in one bot, say. It takes no new code in this folder or in `tools/exam`. Its own code is on main, frozen, and its free check has passed:

1. A page `next.json` beside the others, all in quotes: `called` (its name in words), `agent`, `frozen in`, `label`, `speed`, `attackers`, `fakes weakness` (a figure like `+10.0 ± 0.5`), `how`.
   `agent` is its whole name with `{b}` for the outside bot's file, or `{r4}`: `council:plcp:{b}&map=1&...&river=0.2`. A clock, a blind guess that grows and a focus on its own hand are refused.
2. In `settings.json`: `fifth` says `next.json`, `judging seeds` says `1,316,722 to 1,316,724`. Whoever is the bot by then keeps its switch, the others say `no`. The owner's words are asked again, for this launch.
3. `frozen in` of the one that sits again may name an older commit than the new code. `prepare.py sources` then stops. Its makers first show that it still plays the same moves, and name the new commit.
4. The steps above, with `cloud-exam-outside-2.env`, `exam-outside-2.json` and `~/exam-outside-2` in every command. `prepare.py` makes these names itself, and the run is called `exam-outside-2`.

**If something isn't as it must be**

- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner
  hears it first.
- **"Another checksum"**: the outside bot's file isn't the pinned one any more. Nothing was played. Don't launch again.
- **"r4-river isn't played"** is no fault: R4's own river has too little to repair (`PLAN.md`, "The look at R4's river"). The others go on.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.
